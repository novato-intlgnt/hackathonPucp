"""Diagnose frozen stacks and test a small regional V gate on F2/F3."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08c_exposure import inputs, paired_mse, wind_scores
from phase08c_field import SCALE, design, hourly_center, select
from phase08c_privileged import regional_support
from phase08c_selection import score
from phase08b_session13 import ROOT, p, predictions, read, transfer, write
from phase08b_session11 import parity


def regional(x, y, dates, fit, query, cutoff, support, grid, stack):
    start = perf_counter()
    _, ids, weights = support
    target = weights.T @ y[..., 2:].reshape(len(y), -1, 2)
    features = x.reshape(len(x), -1).astype(float)
    speed = np.linalg.norm(x[..., 2:4], axis=-1).mean((1, 2))
    hours = p.utc_hour(dates)
    labels = (target / SCALE).reshape(len(y), -1)

    def ridge(train, evaluate, split):
        penalty = select(features, labels, dates, train, split)
        a, b = design(features, train, evaluate, dates)
        yy, _, center = hourly_center(labels, train, evaluate, dates)
        coef = np.linalg.solve(a.T @ a + penalty * np.eye(a.shape[1]), a.T @ yy)
        return ((b @ coef + center).reshape(-1, weights.shape[1], 2) * SCALE)[..., 1]

    early, inner = fit & (dates < cutoff), fit & (dates >= cutoff)
    inner &= hours != 0
    threshold = np.median(speed[early & (hours != 0)])
    climate = hourly_center(target, early, inner, dates)[2][..., 1]
    difference = ridge(early, inner, dates[early][early.sum() // 2]) - climate
    residual = target[inner, :, 1] - climate

    def coefficient(rows):
        d = difference[rows]
        return float(np.clip(np.sum(d * residual[rows]) / (np.sum(d*d) + d.size), 0, 1))

    constant = coefficient(slice(None))
    low = coefficient(speed[inner] < threshold)
    high = coefficient(speed[inner] >= threshold)
    base = hourly_center(target, fit, query, dates)[2][..., 1]
    direct = ridge(fit, query, cutoff)
    truth = target[query]
    utc = hours[query]
    active = utc != 0
    gate = np.where(speed[query] >= threshold, high, low)[:, None]
    # The same group-level correction is added to M03 V, preserving its local anomaly.
    stack_mean = stack[..., 3].reshape(len(stack), -1) @ weights
    threshold_wind = np.quantile(np.linalg.norm(target[fit], axis=-1), .9)
    report = dict(speed_threshold=float(threshold), alpha=[constant, low, high], arms={},
                  fit_predict_seconds=perf_counter() - start)
    for name, pred in {"climate": base, "ridge": direct,
                       "constant": base + constant * (direct-base),
                       "adaptive": base + gate * (direct-base)}.items():
        intense = np.linalg.norm(truth[active], axis=-1) >= threshold_wind
        error = pred - truth[..., 1]
        corrected = stack.copy()
        corrected[active, ..., 3] += (pred-stack_mean)[active][:, ids].reshape(-1, *grid["dem"].shape)
        np.testing.assert_array_equal(corrected[~active], stack[~active])
        report["arms"][name] = dict(
            regional_rmse_v=float(np.sqrt(np.mean(error[active]**2))),
            intense_rmse_v=float(np.sqrt(np.mean(error[active][intense]**2))),
            rmse_v_00=float(np.sqrt(np.mean(error[~active]**2))),
            paired=paired_mse((base-truth[..., 1])[active, None, :, None],
                              error[active, None, :, None], dates[query][active]),
            fine=score(stack, corrected, y[query], dates[query]))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--variant-dir", type=Path, nargs="+",
                        help="C03 replacement directories in F2/F3 order, or one for --fold")
    parser.add_argument("--raw-weights", action="store_true", help="Use the ordinary EMA control archive")
    parser.add_argument("--fold", choices=("F2", "F3"))
    args = parser.parse_args()
    folds = (args.fold,) if args.fold else ("F2", "F3")
    if args.variant_dir and len(args.variant_dir) != len(folds):
        parser.error("Provide one replacement directory for each selected fold")
    if args.raw_weights and not args.variant_dir:
        parser.error("--raw-weights requires --variant-dir")
    x, y, dates, grid = inputs()
    develop = dates < "2024061600"
    x, y, dates = x[develop], y[develop], dates[develop]
    support = regional_support(grid)
    _, ids, weights = support
    runs = ROOT / ".local-runs"
    args.out.mkdir(parents=True, exist_ok=False)
    aggregate = []
    for fold_index, fold in enumerate(folds):
        fit, outer = p.fold_masks(dates, fold)
        times = dates[outer]
        _, fields, members = predictions(runs, fold, times, y[outer])
        sk = fields["SK02-replace"]
        z06 = transfer(x, y, dates, grid, fit, outer, sk)
        keep = p.utc_hour(times) % 3 == 0
        query = outer & (p.utc_hour(dates) % 3 == 0)
        times, sk, truth = times[keep], sk[keep], y[query]
        utc = p.utc_hour(times)

        def load_ral(folder, raw_weights=False):
            with np.load(folder / ("outer_raw.npz" if raw_weights else "outer.npz")) as archive:
                np.testing.assert_array_equal(archive["dates"], dates[outer])
                pred = archive["prediction"][keep]
            if not raw_weights:
                parity(p.metrics(pred, truth, times), read(folder / f"{fold}.json")["metrics"])
            return pred

        def finalize(pred):
            result = pred.copy()
            result[..., 0] = result[..., 0].clip(0, 100)
            result[utc == 0] = z06[keep][utc == 0]
            return result

        members["kernel_residual"] = fields["SK02"]
        fields = {name: pred[keep] for name, pred in members.items()}
        for name in ("C02", "C03", "C03-S"):
            fields[name] = load_ral(runs / f"phase08c-{name}-{fold}-cpu-s0")
        c02, c03 = fields["C02"], fields["C03"]
        raw = .75*sk + .125*c02 + .125*c03
        fields.update(SK02=sk, M00=finalize(sk), M02=finalize(.75*sk+.25*c03), M03=finalize(raw))
        frozen = read(runs / "phase08c-session5-mixes-F2F3" / f"{fold}.json")["clipped_blends"]
        for name in ("M00", "M02", "M03"):
            parity(p.metrics(fields[name], truth, times), frozen[name])
        if args.variant_dir:
            new = load_ral(args.variant_dir[fold_index], args.raw_weights)
            fields.update(new=new, M02_new=finalize(.75*sk+.25*new),
                          M03_new=finalize(.75*sk+.125*c02+.125*new))
        ref = (sk-truth)[utc != 0].reshape(-1, 4).astype(float)
        threshold = np.quantile(np.linalg.norm(y[fit & (p.utc_hour(dates)%3 == 0), ..., 2:], axis=-1), .9)
        summary = {}
        for name, pred in fields.items():
            error = (pred-truth).astype(float)
            coarse = weights.T @ error.reshape(len(error), -1, 4)
            regional_error = coarse[:, ids].reshape(error.shape)
            local = error-regional_error
            np.testing.assert_allclose(np.mean(local*regional_error, axis=(0,1,2)), 0, atol=1e-10)
            err = error[utc != 0].reshape(-1, 4)
            summary[name] = dict(metrics=p.metrics(pred, truth, times),
                                 by_utc={int(h): np.sqrt(np.mean(error[utc==h]**2, axis=(0,1,2))).tolist()
                                         for h in np.unique(utc)},
                                 regional_rmse=np.sqrt(np.mean(coarse**2, axis=(0,1))).tolist(),
                                 local_rmse=np.sqrt(np.mean(local**2, axis=(0,1,2))).tolist(),
                                 common_error_second_moment=(err*ref).mean(0).tolist(),
                                 error_correlation=[float(np.corrcoef(a,b)[0,1]) for a,b in zip(err.T,ref.T)],
                                 wind=wind_scores(pred[..., 2:], truth[..., 2:], threshold))
        pairs = {"M02-M00": (fields["M00"], fields["M02"]),
                 "M03-M02": (fields["M02"], fields["M03"])}
        if args.variant_dir:
            pairs.update({name: (fields[name], fields[f"{name}_new"]) for name in ("M02", "M03")})
            pairs["C03"] = c03, fields["new"]
            pairs["M02_new-M03"] = fields["M03"], fields["M02_new"]
        else:
            for name, member in (("C02", c02), ("C03", c03)):
                without = (raw-.125*member)/.875
                for scope, channels in (("RH-T", slice(2)), ("U-V", slice(2,None))):
                    partial = raw.copy()
                    partial[..., channels] = without[..., channels]
                    pairs[f"{name}-{scope}"] = finalize(partial), fields["M03"]
        report = dict(fields=summary, paired={name: score(a,b,truth,times) for name,(a,b) in pairs.items()})
        if not args.variant_dir:
            official = p.utc_hour(dates)%3 == 0
            report["regional"] = regional(x[official], y[official], dates[official], fit[official],
                                          query[official], dict(F2="2024041600", F3="2024051600")[fold],
                                          support, grid, fields["M03"])
        write(args.out / f"{fold}.json", report)
        aggregate.append((pairs, truth, times))
    if len(aggregate) == 2:
        (a, ya, ta), (b, yb, tb) = aggregate
        write(args.out / "F2-F3.json", {name: score(np.concatenate([a[name][0],b[name][0]]),
              np.concatenate([a[name][1],b[name][1]]), np.concatenate([ya,yb]), np.concatenate([ta,tb]))
              for name in a})


if __name__ == "__main__":
    main()
