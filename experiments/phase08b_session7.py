"""Development-only seasonal controls and fixed production statistical models."""

import argparse
from dataclasses import replace
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from phase08b import ROOT, audit, bootstrap, eof, features, load_fit, p, peak_ram, read, ridge_weights, wind, write
from phase08b_session5 import FULL, wind_diagnostics


def seasonal_fit(x, y, dates, grid, cutoff, design):
    original = p.FittedFold.fit(x, y, dates, grid, None)
    index = p.hourly_index(np.concatenate((dates, [cutoff])))
    age = (index[-1] - index[:-1]) / 24
    weights = {
        "original": np.ones(len(dates)),
        "days30": (age <= 30).astype(float),
        "half15": np.exp2(-age / 15),
    }[design]
    hours = p.utc_hour(dates)
    cx, cy = original.gfs_climate.copy(), original.wrf_climate.copy()
    effective = []
    for hour in range(24):
        selected = (hours == hour) & (weights > 0)
        w = weights[selected]
        effective.append(float(w.sum() ** 2 / (w @ w)) if len(w) else 0.)
        if design != "original" and len(w):
            cx[hour] = np.average(x[selected], axis=0, weights=w)
            cy[hour] = np.average(y[selected], axis=0, weights=w)
    fitted = replace(original, gfs_climate=cx, wrf_climate=cy)
    if design != "original":
        fitted = replace(fitted, residual_scaling=p.Scaling.fit(y - fitted.baseline(x, dates)))
    return fitted, effective


def errors(delta):
    flat = delta.reshape(-1, 4)
    return dict(rmse=np.sqrt(np.square(flat).mean(0)).tolist(),
                mae=np.abs(flat).mean(0).tolist(), bias=flat.mean(0).tolist(),
                variance=flat.var(0).tolist())


def evaluate(pred, truth, times, elevation, threshold, reference=None):
    hours = p.utc_hour(times)
    official = hours % 3 == 0
    delta = pred.astype(np.float64) - truth
    result = dict(official=p.metrics(pred, truth, times),
                  all_hours=p.metrics(pred, truth, times, official_hours=False),
                  residual=errors(delta[official]),
                  utc={str(h): errors(delta[hours == h]) for h in np.unique(hours)},
                  elevation={str(k): errors(delta[official][:, elevation == k]) for k in np.unique(elevation)},
                  spatial_residual_std=delta[official].std(axis=(1, 2)).mean(0).tolist(),
                  rh_saturation95=float((pred[official, ..., 0] >= 95).mean()),
                  wind=wind_diagnostics(pred[official], truth[official], threshold))
    if reference is not None:
        control = p.metrics(reference, truth, times)
        result["contribution"] = ((np.array(control["rmse"]) - result["official"]["rmse"]) / (4 * p.REF)).tolist()
        result["ci95_days3"] = bootstrap(reference[official], pred[official], truth[official], times[official], 3)
    return result


def distribution(gfs, wrf, anomalies, times, elevation, threshold):
    def describe(field):
        field = field.reshape(-1, 4)
        speed = np.hypot(field[:, 2], field[:, 3])
        return dict(mean=field.mean(0).tolist(), std=field.std(0).tolist(),
                    quantiles=np.quantile(field, [.1, .5, .9], axis=0).tolist(),
                    saturation95=float((field[:, 0] >= 95).mean()),
                    speed_quantiles=np.quantile(speed, [.1, .5, .9]).tolist(),
                    direction_octants=np.histogram(np.arctan2(-field[speed >= .5, 2],
                                                              -field[speed >= .5, 3]),
                                                    bins=8, range=(-np.pi, np.pi))[0].tolist(),
                    strong_frequency=float((speed >= threshold).mean()))

    months = times.astype(str).astype("U6")
    hours = p.utc_hour(times)
    result = {}
    for month in np.unique(months):
        result[month] = groups = {}
        for hour in np.unique(hours[months == month]):
            rows = (months == month) & (hours == hour)
            for band in np.unique(elevation):
                cells = elevation == band
                a, b = gfs[rows][:, cells], wrf[rows][:, cells]
                anomaly = anomalies[rows][:, cells]
                groups[f"{hour:02d}/{band}"] = dict(hours=int(rows.sum()), gfs=describe(a), wrf=describe(b),
                    gfs_error=errors(a.astype(float) - b),
                    anomaly_quantiles=np.quantile(anomaly.reshape(-1, 4), [.1, .5, .9], axis=0).tolist(),
                    wrf_spatial_std=b.std(axis=1).mean(axis=0).tolist())
        result[month]["wrf_diurnal_amplitude"] = np.ptp(
            [wrf[(months == month) & (hours == hour)].mean(axis=(0, 1, 2))
             for hour in np.unique(hours[months == month])], axis=0).tolist()
    return result


def ensembles(hist, fold, fields, truth, times, elevation, threshold):
    saved = read(hist / "session6-regimes.json")["folds"][fold]
    members = {}
    for name in (*FULL, "W01", "W02"):
        with np.load(hist / fold / name / "outer.npz") as archive:
            np.testing.assert_array_equal(archive["dates"], times)
            members[name] = archive["pred"]
    b = sum(members[name] * np.float32(weight) for name, weight in FULL.items())
    originals = dict(E04=members["E04"], B=b)
    policies = {"B": [np.full(4, FULL[name], np.float32) for name in FULL]}
    if saved["weights"] is not None:
        vectors = [*saved["weights"][:2], *saved["wind_weights"]]
        policies["UV8"] = np.array([np.pad(v, (0, 8-len(v))) for v in vectors], np.float32).T
        groups = saved["pilots"]["regimes"]["fitted"]["utc"]
        weights = np.stack([np.array([np.pad(v, (0, 8-len(v))) for v in groups[str(g)]],
                                     np.float32).T for g in range(4)])
        policies["UV8-UTC"] = weights[p.utc_hour(times) // 6].transpose(1, 0, 2)[:, :, None, None, :]
        for name, key in (("UV8", "B-variable-UV8"), ("UV8-UTC", "Regime-utc")):
            originals[name] = sum(field * w for field, w in zip(members.values(), policies[name]))
            np.testing.assert_allclose(p.metrics(originals[name], truth, times)["skill"],
                                       saved["metrics"][key]["skill"], atol=1e-7)
    official = p.utc_hour(times) % 3 == 0
    names = [*originals, *fields]
    error = [(field[official].astype(float) - truth[official]).reshape(-1, 4)
             for field in [(originals | fields)[name] for name in names]]
    moments, correlations = [], []
    for v in range(4):
        e = np.stack([a[:, v] for a in error], axis=1)
        moments.append((e.T @ e / len(e)).tolist())
        correlations.append(np.corrcoef(e.T).tolist())
    comparisons = {}
    for reference, original in originals.items():
        for candidate in fields:
            if candidate in ("SR00", "SK00"):
                continue
            field = fields[candidate]
            for fraction in (.25, .5):
                key = f"{reference}+{candidate}/{fraction}"
                comparisons[key] = evaluate((1-fraction)*original + fraction*field, truth,
                                            times, elevation, threshold, original)
            if reference in policies:
                member = {"SR": "ridge_eof", "SK": "kernel_residual"}.get(candidate[:2], "E04")
                weight = policies[reference][list(members).index(member)]
                replaced = original + weight * (field - members[member])
                comparisons[f"{reference}/{candidate}-replace"] = evaluate(
                    replaced, truth, times, elevation, threshold, original)
    return dict(names=names, second_moments=moments, correlations=correlations,
                biases=[a.mean(0).tolist() for a in error], comparisons=comparisons)


def neural_run(out, fold, candidate, x, y, dates, grid, cfg, hashes, selection_from=None):
    from types import SimpleNamespace
    from shutil import copyfile
    from phase08b_refit import fit_predict

    design, weighted = {"S01": ("days30", False), "S02": ("half15", False),
                        "S03": ("half15", True), "S04": ("original", True),
                        "TH01": ("original", False), "TH02": ("half15", False),
                        "M02": ("original", False)}[candidate]
    thermo = candidate.startswith("TH")
    start, end = audit.CUTS[fold]
    inner = cfg["inner_start"][fold]
    opts = SimpleNamespace(seed=0, device="cuda" if torch.cuda.is_available() else "cpu")
    config = dict(candidate=candidate, climate=design, loss_half_days=15 if weighted else None,
          fold=fold, start=start, end=end, inner=inner, hashes=hashes, seed=0, device=opts.device,
          reference_config="experiments/configs/phase08b_neural.json")
    if candidate == "M02":
        config["causal_gfs_context_days"] = 3
    epoch = None
    if selection_from is not None:
        if config != read(selection_from / "config.json"):
            raise ValueError("Archived selection has a different configuration")
        epoch = read(selection_from / "selection.json")["selected_epoch"]
        if not 1 <= epoch <= cfg["epochs"]:
            raise ValueError("Archived selection epoch is invalid")
    out.mkdir(parents=True, exist_ok=False)
    write(out / "config.json", config)
    if selection_from is not None:
        for file in ("selection.json", "selection.jsonl"):
            copyfile(selection_from / file, out / file)
    for stage, cutoff, stop in (("selection", inner, start), ("refit", start, end)):
        if stage == "selection" and epoch is not None:
            continue
        fit = dates < cutoff
        val = (dates >= cutoff) & (dates < stop)
        fitted, effective = seasonal_fit(x[fit], y[fit], dates[fit], grid, cutoff, design)
        index = p.hourly_index(np.concatenate((dates[fit], [cutoff])))
        weights = np.exp2((index[:-1] - index[-1]) / (15 * 24)) if weighted else None
        context = None
        if candidate == "M02":
            from phase08b_multiscale import slow_component

            rows = fit | val
            time = dates[rows]
            anomaly = x[rows] - fitted.gfs_climate[p.utc_hour(time)]
            slow, _, _, _ = slow_component(anomaly, time, config["causal_gfs_context_days"])
            scale = slow[:fit.sum()].std(axis=(0, 1, 2))
            context = torch.from_numpy(slow / np.where(scale > 0, scale, 1))
        pred, _, cost = fit_predict("TH" if thermo else "E04", x[fit], y[fit], dates[fit], x[val], dates[val], grid,
            opts, cfg, out / f"{stage}.jsonl", epochs=epoch, monitor=y[val] if epoch is None else None,
            fitted_override=fitted, temporal_weights=weights, context=context)
        if stage == "selection":
            epoch = cost["selected_epoch"]
        else:
            dem = grid["dem"]
            elevation = np.digitize(dem, np.quantile(dem, [1/3, 2/3]))
            threshold = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), .9)
            with np.load(ROOT / ".local-runs/phase08b-s3" / fold / "E04/outer.npz") as archived:
                np.testing.assert_array_equal(archived["dates"], dates[val])
                if thermo:
                    pred[..., 2:] = archived["pred"][..., 2:]
                cost["metrics"] = evaluate(pred, y[val], dates[val], elevation, threshold, archived["pred"])
            np.savez(out / "outer.npz", dates=dates[val], pred=pred)
        cost.update(climate_effective_hours=effective, selected_epoch=epoch)
        if weighted:
            cost.update(loss_weight_quantiles=np.quantile(weights, [0, .1, .5, .9, 1]).tolist(),
                        loss_effective_hours=float(weights.sum() ** 2 / (weights @ weights)))
        write(out / f"{stage}.json", cost)
        print(f"{fold} {candidate} {stage}: epoch {epoch}", flush=True)


def causal_training(x, y, dates, grid):
    index = p.hourly_index(dates)
    repeated = {stamp for group in audit.repeated_frames(y, dates) for stamp in group}
    clean = ~np.isin(dates, list(repeated))
    rows = np.flatnonzero(clean & (index >= index[0] + 14*24))
    observed = p.interpolate(x, grid)
    return clean, rows, observed


def causal_baseline(y, dates, clean, rows, observed, design):
    index = p.hourly_index(dates)
    hours = p.utc_hour(dates)
    residual = y - observed
    dynamic = []
    for row in rows:
        age = (index[row] - index) / 24
        previous = (age > 0) & (hours == hours[row]) & clean
        if design == "days30":
            window = previous & (age <= 30)
            if window.any():
                previous = window
        assert previous.any()
        w = np.ones(previous.sum()) if design == "days30" else np.exp2(-age[previous] / 15)
        dynamic.append(observed[row] + np.average(residual[previous], axis=0, weights=w))
    return np.asarray(dynamic)


def causal_pilot(x, y, dates, grid, n, count, cutoff):
    clean, rows, observed = causal_training(x[:n], y[:n], dates[:n], grid)
    times, truth = dates[n:count], y[n:count]
    results = {}
    for design in ("days30", "half15"):
        fitted, _ = seasonal_fit(x[:n][clean], y[:n][clean], dates[:n][clean], grid, cutoff, design)
        fixed = fitted.baseline(x[rows], dates[rows])
        dynamic = causal_baseline(y[:n], dates[:n], clean, rows, observed, design)
        frozen = fitted.baseline(x[n:count], times)
        static_residual = y[rows] - fixed
        causal_residual = y[rows] - dynamic
        static = frozen + static_residual.mean(axis=(0, 1, 2))
        causal = frozen + causal_residual.mean(axis=(0, 1, 2))
        official = p.utc_hour(times) % 3 == 0
        results[design] = dict(rows=len(rows), excluded_duplicate_hours=int((~clean).sum()), warmup_days=14,
            fit_static=errors(static_residual), fit_causal=errors(causal_residual),
            exterior_static=p.metrics(static, truth, times), exterior_causal=p.metrics(causal, truth, times),
            ci95_days3=bootstrap(static[official], causal[official], truth[official], times[official], 3))
    return results


def latency_f3(x, y, dates, grid, config):
    start, end = audit.CUTS["F3"]
    n, count = int((dates < start).sum()), int((dates < end).sum())
    fitted, _ = seasonal_fit(x[:n], y[:n], dates[:n], grid, start, "half15")
    residual = torch.from_numpy(y[:n] - fitted.baseline(x[:n], dates[:n]))
    mean, scale, centered, basis, _ = eof(residual, residual[:1], [config["ridge_eof_rank"]])
    coefficients = centered @ basis
    kernel_mean = residual.mean(0)
    kernel_target = (residual - kernel_mean).flatten(1)
    batch = 32
    samples = {"SR02": [], "SK02": []}
    for begin in range(n, count - batch + 1, batch):
        rows = np.r_[0:n, begin:begin+batch]
        for name in samples:
            tick = perf_counter()
            values = features(x[rows], dates[rows], np.arange(len(rows)) < n, config["lags_hours"])
            base = fitted.baseline(x[rows[n:]], dates[rows[n:]])
            if name == "SR02":
                offset = values[:n].mean(0)
                w = ridge_weights(values[:n]-offset, values[n:]-offset, config["ridge_alpha_per_row"])
                field = base + (((w @ coefficients) @ basis.T).reshape(base.shape) * scale + mean).numpy()
            else:
                w = ridge_weights(values[:n], values[n:], config["kernel_alpha_per_row"], kernel=True)
                field = base + ((w @ kernel_target).reshape(base.shape) + kernel_mean).numpy()
            elapsed = 1000 * (perf_counter() - tick)
            assert np.isfinite(field).all()
            if begin > n:
                samples[name].append(elapsed)
    return dict(batch_hours=batch, warmup_batches=1, fit_hours=n, device="cpu",
                context="3h exact lags, no observations outside fit and benchmark batch",
                scope="feature construction, solve and field decode with fitted residual representation",
                trials_ms=samples, p50_p95_ms={k: np.quantile(v, [.5, .95]).tolist() for k, v in samples.items()},
                peak_ram_bytes=peak_ram())


def neural_comparisons(historical, runs, fold, truth, times, elevation, threshold):
    paths = {"S00": historical / fold / "E04"}
    paths.update({f"S0{i}": runs / fold / f"S0{i}" for i in range(1, 5)})
    predictions = {}
    for name, folder in paths.items():
        with np.load(folder / "outer.npz") as archive:
            np.testing.assert_array_equal(archive["dates"], times)
            predictions[name] = archive["pred"]
    pairs = (("S00", "S01"), ("S00", "S02"), ("S00", "S04"), ("S02", "S03"), ("S04", "S03"))
    return {f"{candidate}-vs-{reference}": evaluate(predictions[candidate], truth, times, elevation,
                                                    threshold, predictions[reference])
            for reference, candidate in pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--ensembles-from", type=Path)
    mode.add_argument("--neural-mix-from", type=Path)
    mode.add_argument("--neural-compare-from", type=Path)
    mode.add_argument("--diagnostics-from", type=Path)
    mode.add_argument("--causal", action="store_true")
    mode.add_argument("--ridge30", action="store_true")
    mode.add_argument("--latency", action="store_true")
    mode.add_argument("--neural", nargs="+", choices=("S01", "S02", "S03", "S04", "TH01", "TH02", "M02"))
    parser.add_argument("--selection-from", type=Path)
    parser.add_argument("--mix-candidate", choices=("S01", "S02"), default="S02")
    parser.add_argument("--fold", choices=("F1", "F2", "F3"), default="F3")
    args = parser.parse_args()
    torch.set_num_threads(4)
    cfg = read(ROOT / "experiments/configs/phase08b_production.json")
    data = ROOT / "data"
    hashes = {name: audit.inventory(data / name)["sha256"] for name in ("train.npz", "static.npz")}
    assert all(hashes[name] == cfg["input_sha256"][name] for name in hashes)
    x, y, dates, grid = load_fit(data, False)
    assert len(dates) == 2599
    hist = ROOT / ".local-runs/phase08b-s3"
    if args.neural:
        neural = read(ROOT / "experiments/configs/phase08b_neural.json")
        for candidate in args.neural:
            neural_run(args.out / args.fold / candidate, args.fold, candidate, x, y, dates, grid, neural, hashes,
                       args.selection_from)
        return
    historical = read(hist / "session6-interim.json")["folds"]
    args.out.mkdir(parents=True, exist_ok=False)
    stat = cfg["statistics"]
    if args.latency:
        write(args.out / "F3.json", latency_f3(x, y, dates, grid, stat))
        return
    dem = grid["dem"]
    limits = np.quantile(dem, [1/3, 2/3])
    elevation = np.digitize(dem, limits)
    for fold, n in zip(("F1", "F2", "F3"), (903, 1520, 2239)):
        if (args.neural_mix_from or args.neural_compare_from) and fold != args.fold:
            continue
        started = perf_counter()
        start, end = audit.CUTS[fold]
        count = int((dates < end).sum())
        assert int((dates < start).sum()) == n and count > n
        times, truth = dates[n:count], y[n:count]
        threshold = float(np.quantile(np.hypot(y[:n, ..., 2], y[:n, ..., 3]), .9))
        if args.neural_compare_from:
            write(args.out / f"{fold}.json", neural_comparisons(hist, args.neural_compare_from,
                                                               fold, truth, times, elevation, threshold))
            return
        if args.neural_mix_from:
            with np.load(args.neural_mix_from / fold / args.mix_candidate / "outer.npz") as archive:
                np.testing.assert_array_equal(archive["dates"], times)
                fields = {args.mix_candidate: archive["pred"]}
            write(args.out / f"{fold}.json", ensembles(hist, fold, fields, truth, times, elevation, threshold))
            return
        if args.diagnostics_from:
            official = p.utc_hour(times) % 3 == 0
            months = times.astype(str).astype("U6")
            bounds = (float(np.median(np.hypot(y[:n, ..., 2], y[:n, ..., 3]))), threshold)
            with np.load(args.diagnostics_from / f"{fold}.npz") as archive:
                np.testing.assert_array_equal(archive["dates"], times)
                report = {}
                for name in archive.files:
                    if name == "dates":
                        continue
                    field = archive[name]
                    report[name] = dict(wind=wind(field[official], truth[official], bounds),
                        period={m: p.metrics(field[months == m], truth[months == m], times[months == m])
                                for m in np.unique(months) if (official & (months == m)).any()})
            write(args.out / f"{fold}.json", report)
            print(f"{fold}: vector and period diagnostics saved", flush=True)
            continue
        if args.causal:
            write(args.out / f"{fold}.json", causal_pilot(x, y, dates, grid, n, count, start))
            print(f"{fold}: causal pilot saved", flush=True)
            continue
        if args.ensembles_from:
            with np.load(args.ensembles_from / f"{fold}.npz") as archive:
                np.testing.assert_array_equal(archive["dates"], times)
                fields = {name: archive[name] for name in archive.files if name.startswith(("SR", "SK"))}
            write(args.out / f"{fold}.json", ensembles(hist, fold, fields, truth, times, elevation, threshold))
            print(f"{fold}: ensembles verified and saved", flush=True)
            continue
        inputs = features(x[:count], dates[:count], np.arange(count) < n, stat["lags_hours"])
        center = inputs[:n].mean(0)
        alpha = .30 if args.ridge30 else stat["ridge_alpha_per_row"]
        linear = ridge_weights(inputs[:n]-center, inputs[n:]-center, alpha)
        if args.ridge30:
            alternatives = {}
            for j, design in enumerate(("original", "days30", "half15")):
                if not j:
                    archived = hist / fold / "ridge_selected"
                    if read(archived / "report.json")["ridge_alpha"] != alpha:
                        raise ValueError(f"{fold}: archived Ridge control must use alpha {alpha}n")
                    with np.load(archived / "outer.npz") as archive:
                        np.testing.assert_array_equal(archive["dates"], times)
                        reference = pred = archive["pred"]
                else:
                    fitted, _ = seasonal_fit(x[:n], y[:n], dates[:n], grid, start, design)
                    base = fitted.baseline(x[:count], dates[:count])
                    residual = torch.from_numpy(y[:n] - base[:n])
                    mean, scale, centered, basis, _ = eof(residual, residual[:1], [stat["ridge_eof_rank"]])
                    pred = base[n:] + (((linear @ (centered @ basis)) @ basis.T).reshape(truth.shape) * scale + mean).numpy()
                alternatives[f"SR{j:02d}-alpha30"] = evaluate(pred, truth, times, elevation, threshold, reference if j else None)
            write(args.out / f"{fold}.json", dict(alpha_per_row=alpha, metrics=alternatives,
                  seconds=perf_counter()-started, peak_ram_bytes=peak_ram()))
            print(f"{fold}: Ridge 0.30n saved", flush=True)
            continue
        kernel = ridge_weights(inputs[:n], inputs[n:], stat["kernel_alpha_per_row"], kernel=True)
        fields, reports = {}, {}
        for i, design in enumerate(("original", "days30", "half15")):
            tick = perf_counter()
            fitted, effective = seasonal_fit(x[:n], y[:n], dates[:n], grid, start, design)
            base = fitted.baseline(x[:count], dates[:count])
            control = fields.get("Climate-original")
            name = "Climate-" + design
            fields[name] = base[n:].copy()
            reports[name] = evaluate(fields[name], truth, times, elevation, threshold, control)
            np.testing.assert_allclose(reports[name]["official"]["rmse"],
                historical[fold]["metrics"][name]["rmse"], rtol=1e-6, atol=1e-7)
            reports[name]["effective_hours_by_utc"] = effective
            reports[name]["seconds"] = perf_counter() - tick
            residual = torch.from_numpy(y[:n] - base[:n])
            for prefix, member in (("SR", "ridge_eof"), ("SK", "kernel_residual")):
                tick = perf_counter()
                name = f"{prefix}{i:02d}"
                if not i:
                    with np.load(hist / fold / member / "outer.npz") as archive:
                        np.testing.assert_array_equal(archive["dates"], times)
                        fields[name] = archive["pred"]
                    control = None
                else:
                    if prefix == "SR":
                        mean, scale, centered, basis, _ = eof(residual, residual[:1], [stat["ridge_eof_rank"]])
                        correction = (((linear @ (centered @ basis)) @ basis.T).reshape(truth.shape) * scale + mean)
                    else:
                        mean = residual.mean(0)
                        correction = (kernel @ (residual - mean).flatten(1)).reshape(truth.shape) + mean
                    fields[name] = base[n:] + correction.numpy()
                    control = fields[prefix + "00"]
                reports[name] = evaluate(fields[name], truth, times, elevation, threshold, control)
                if not i:
                    np.testing.assert_allclose(reports[name]["official"]["rmse"],
                        read(hist / fold / member / "report.json")["metrics"]["official"]["rmse"], rtol=1e-6)
                reports[name]["seconds"] = perf_counter() - tick
        np.savez(args.out / f"{fold}.npz", dates=times, **fields)
        write(args.out / f"{fold}.json", dict(fit_hours=n, hashes=hashes, stats=stat, elevation_m=limits.tolist(),
            strong_wind_ms=threshold, metrics=reports, seconds=perf_counter()-started, peak_ram_bytes=peak_ram()))
        print(f"{fold}: verified and saved", flush=True)
    if args.ensembles_from or args.diagnostics_from or args.causal or args.ridge30:
        return
    original, _ = seasonal_fit(x[:903], y[:903], dates[:903], grid, audit.CUTS["F1"][0], "original")
    threshold = float(np.quantile(np.hypot(y[:903, ..., 2], y[:903, ..., 3]), .9))
    write(args.out / "distribution.json", distribution(p.interpolate(x, grid), y, y-original.wrf_climate[p.utc_hour(dates)],
                                                        dates, elevation, threshold))


if __name__ == "__main__":
    main()
