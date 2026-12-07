"""08C development comparison of full Ridge, EOF and supervised output rank."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08c_exposure import inputs, summaries, wind_scores
from phase08b_session13 import ROOT, bootstrap, p, peak_ram, predictions, transfer, write

RANK = 64
SCALE = np.array(p.REF[2:])
ALPHAS = (.1, 1., 10.)


def modes(x, y, query, alpha, rank):
    gram = x @ x.T
    values, left = np.linalg.eigh(gram)
    values = values.clip(0)
    cross = left.T @ y
    coef = (x.T @ left / (values + alpha)) @ cross
    tick = perf_counter()
    full = query @ coef
    yield "R0", full, coef.size, None, (perf_counter()-tick)/len(query)
    for key, weight in (("R1", np.ones_like(values)),
                        ("R2", np.sqrt(values/(values+alpha))),
                        ("fitted_truncation", values/(values+alpha))):
        weighted = weight[:, None]*cross
        ev, vec = np.linalg.eigh(weighted @ weighted.T)
        basis = (weighted.T @ vec[:, -rank:]) / np.sqrt(ev[-rank:])
        np.testing.assert_allclose(basis.T @ basis, np.eye(rank), atol=1e-6)
        factor = coef @ basis
        tick = perf_counter()
        prediction = query @ factor @ basis.T
        latency = (perf_counter()-tick)/len(query)
        reconstruction = np.mean((y - y @ basis @ basis.T)**2)
        yield key, prediction, rank*(x.shape[1]+y.shape[1]-rank), float(reconstruction), latency


def hourly_center(features, fit, query, dates):
    h = p.utc_hour(dates)
    center = np.stack([features[fit & (h == i)].mean(0) if (fit & (h == i)).any()
                       else features[fit].mean(0) for i in range(24)])
    return features[fit]-center[h[fit]], features[query]-center[h[query]], center[h[query]]


def design(x, fit, query, dates):
    train, test, _ = hourly_center(x, fit, query, dates)
    scale = train.std(0)
    scale[scale < 1e-8] = 1
    return train/scale, test/scale


def select(features, labels, dates, prefix, cutoff):
    fit, query = prefix & (dates < cutoff), prefix & (dates >= cutoff)
    x, q = design(features, fit, query, dates)
    y, target, _ = hourly_center(labels, fit, query, dates)
    gram = x@x.T
    eig, left = np.linalg.eigh(gram)
    right = left.T@y
    projection = q@x.T@left
    return min(ALPHAS, key=lambda alpha: np.mean((target-(projection/(eig.clip(0)+alpha))@right)**2))


def temporal_probe(raw, y, dates, fit, query, cutoff):
    """Predict domain-mean U/V using real lags or earlier same-hour regime donors."""
    hours = p.hourly_index(dates)
    moments = np.column_stack((raw.mean((1,2)), raw.std((1,2))))
    speeds = np.linalg.norm(raw[...,2:],axis=-1).mean((1,2))
    lags = (-24,-12,-5,-4,-3,-2,-1,0)
    window = p.windows(dates, policy="exact", lags=lags)
    regimes = np.digitize(speeds,np.quantile(speeds[fit & (dates<cutoff)],[1/3,2/3]))
    donors = np.full(len(dates),-1)
    for hour in range(24):
        for regime in range(3):
            group = np.flatnonzero((p.utc_hour(dates)==hour)&(regimes==regime)&window.availability.all(1))
            previous = np.searchsorted(hours[group],hours[group]-48,side="right")-1
            donors[group[previous>=0]] = group[previous[previous>=0]]
    covered = window.availability.all(1)&(donors>=0)
    real = moments[np.maximum(window.source,0)].reshape(len(raw),-1)
    placebo = np.column_stack((real[donors,:-8],moments))
    target = y[...,2:].mean((1,2)).astype(float)
    alpha = select(moments,target,dates,fit&covered,cutoff)
    fit, query = fit&covered, query&covered
    yy,_,center = hourly_center(target,fit,query,dates)
    out = {}
    for key, features in (("instant",moments),("lags",real),("placebo",placebo)):
        x,q = design(features,fit,query,dates)
        pred = q@np.linalg.solve(x.T@x+alpha*np.eye(x.shape[1]),x.T@yy)+center
        out[key] = np.sqrt(np.mean((pred-target[query])**2,axis=0)).tolist()
    return dict(rmse=out,alpha=alpha,fit_hours=int(fit.sum()),query_hours=int(query.sum()))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    rng = np.random.default_rng(0)
    x0, y0 = rng.normal(size=(12,7)), rng.normal(size=(12,9))
    solved = {key: value for key, value, *_ in modes(x0,y0,x0,1,3)}
    coef = np.linalg.solve(x0.T@x0+np.eye(7),x0.T@y0)
    _, _, right = np.linalg.svd(np.vstack((x0@coef, coef)), full_matrices=False)
    np.testing.assert_allclose(solved["R2"], x0@coef@right[:3].T@right[:3], atol=1e-10)

    raw, y, dates, grid = inputs()
    features = raw.reshape(len(raw), -1).astype(float)
    y = y[dates < "2024061600"]
    raw, dates, features = (a[:len(y)] for a in (raw, dates, features))
    labels = (y[...,2:]/SCALE).reshape(len(y),-1)
    official = p.utc_hour(dates)%3==0
    args.out.mkdir(parents=True)
    for fold, cutoff in (("F2","2024041600"),("F3","2024051600")):
        started = perf_counter()
        prefix, outer = p.fold_masks(dates, fold)
        fit, query = prefix & official, outer & official
        alpha = select(features, labels, dates, fit, cutoff)
        x, q = design(features, fit, query, dates)
        fitted = p.FittedFold.fit(raw[prefix],y[prefix],dates[prefix],grid,None)
        anomaly = (fitted.baseline(raw,dates)[...,2:]/SCALE).reshape(len(y),-1)
        _, fields, _ = predictions(ROOT/".local-runs",fold,dates[outer],y[outer])
        sk = transfer(raw,y,dates,grid,prefix,outer,fields["SK02-replace"])[official[outer]]
        truth = y[query]
        threshold = float(np.quantile(np.linalg.norm(y[fit,...,2:],axis=-1),.9))
        base = p.metrics(sk, truth, dates[query])
        out = {}
        pairs = {}
        for formulation, offset in (("A",0),("B",anomaly)):
            yy, _, intercept = hourly_center(labels-offset,fit,query,dates)
            tick = perf_counter()
            full = None
            for name, forecast, count, reconstruction, latency in modes(x,yy,q,alpha,RANK):
                wind = ((forecast+intercept+(anomaly[query] if formulation=="B" else 0))
                        .reshape(*truth.shape[:-1],2)*SCALE)
                forecast_seconds = perf_counter()-tick
                if name == "R0":
                    full = wind
                pred, blend = sk.copy(), sk.copy()
                pred[...,2:] = wind
                blend[...,2:] = .75*sk[...,2:]+.25*wind
                if name == "R1":
                    eof_pred = pred
                if name == "R2":
                    pairs[formulation] = {d:bootstrap(eof_pred,pred,truth,dates[query],d) for d in (1,3,5)}
                difference = wind-truth[...,2:]
                residual = sk[...,2:]-truth[...,2:]
                out[f"{formulation}-{name}"] = dict(
                    metrics=p.metrics(pred,truth,dates[query]), wind=wind_scores(wind,truth[...,2:],threshold),
                    bands=summaries(residual, sk[...,2:]-wind),
                    mixed=p.metrics(blend,truth,dates[query]), mix_ci={
                        d:bootstrap(sk,blend,truth,dates[query],d) for d in (1,3,5)},
                    error_corr=[float(np.corrcoef(a.ravel(),b.ravel())[0,1]) for a,b in
                                zip(np.moveaxis(difference,-1,0),np.moveaxis(residual,-1,0))],
                    seconds=forecast_seconds, matrix_batch_ms_per_hour=1000*latency,
                    intercept_count=8*labels.shape[1], coefficients=int(count),
                    train_reconstruction_mse=reconstruction, rms_change_from_full=float(np.sqrt(np.mean((wind-full)**2))))
                tick = perf_counter()
        write(args.out/f"{fold}.json",dict(fold=fold,ridge=alpha,rank=RANK,base=base,results=out,
                                            r2_vs_eof_ci=pairs,
                                            temporal_probe=temporal_probe(raw,y,dates,fit,query,cutoff),
                                            seconds=perf_counter()-started,peak_ram_bytes=peak_ram()))


if __name__ == "__main__":
    main()
