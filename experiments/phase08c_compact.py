"""Reload compact development bundles and profile batch-one CPU inference."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from phase08b_refit import EXTENDED_LAGS, RAL_LITE, compact_model, cnn
from phase08c_exposure import inputs
from phase08b_session13 import (ROOT, bootstrap, compare, p, peak_ram, predictions,
                                read, transfer, wind_diagnostics, write)


def infer(model, arrays, lags, x, dates, start, batch, profile=None):
    tick = perf_counter()
    hours = p.utc_hour(dates[start:])
    window = p.windows(dates, policy="starter", lags=lags)
    normalized = (x - arrays["x_mean"]) / arrays["x_std"]
    values = normalized[window.source[start:]]
    base = cnn.fields(x[start:], dates[start:], arrays, {"baseline": "anomaly"})
    prepared = perf_counter()
    result = cnn.predict(model, values, hours, base, arrays, "cpu", batch)
    if profile is not None:
        profile.append((1000 * (prepared - tick), 1000 * (perf_counter() - prepared)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    x, y, dates, grid = inputs()
    index = p.hourly_index(dates)
    args.out.mkdir(parents=True)
    aggregate = {name: [] for name in RAL_LITE}
    gates = {name: {} for name in RAL_LITE}
    for fold in ("F2", "F3"):
        fit, query = p.fold_masks(dates, fold)
        start = int(fit.sum())
        stop = start + int(query.sum())
        official = np.flatnonzero(query & (p.utc_hour(dates) % 3 == 0))
        times, truth = dates[query], y[query]
        historical = ROOT / ".local-runs"
        reference, fields, members = predictions(historical, fold, times, truth)
        sk = fields["SK02-replace"]
        m00 = transfer(x, y, dates, grid, fit, query, sk)
        midnight = p.utc_hour(times) == 0
        controls = {"SK02": sk, "M00": m00, reference: fields[reference],
                    **{key: members[key] for key in ("unet", "W01", "W02")}}
        ral = {}
        for key in ("C02", "C03", "C03-S"):
            with np.load(historical / f"phase08c-{key}-{fold}-cpu-s0/outer.npz") as archive:
                np.testing.assert_array_equal(archive["dates"], times)
                ral[key] = archive["prediction"]
        controls["C03-S"] = ral["C03-S"]
        for key, weights in (("M01", (.25, 0)), ("M02", (0, .25)), ("M03", (.125, .125))):
            control = .75 * sk + weights[0] * ral["C02"] + weights[1] * ral["C03"]
            control[midnight] = m00[midnight]
            controls[key] = control
        threshold = float(np.quantile(np.linalg.norm(y[fit & (p.utc_hour(dates) % 3 == 0), ..., 2:],
                                                     axis=-1), .9))
        results = {}
        for name in ("E04", *RAL_LITE):
            path = args.runs / fold / name
            tick = perf_counter()
            with np.load(path / "processing.npz", allow_pickle=False) as archive:
                arrays = dict(archive)
            model = compact_model(name, arrays, "cpu")
            model.load_state_dict(torch.load(path / "weights.pt", map_location="cpu", weights_only=True))
            load_ms = 1000 * (perf_counter() - tick)
            lags = (-2, -1, 0) if name == "E04" else EXTENDED_LAGS
            reloaded = infer(model, arrays, lags, x[:stop], dates[:stop], start, 32)
            with np.load(path / "outer.npz", allow_pickle=False) as archive:
                np.testing.assert_array_equal(archive["dates"], dates[query])
                np.testing.assert_allclose(reloaded, archive["pred"], atol=1e-6, rtol=0)
            if name == "E04":
                baseline = reloaded
                archived = ROOT / ".local-runs/phase08b-s3" / fold / name / "outer.npz"
                with np.load(archived, allow_pickle=False) as archive:
                    np.testing.assert_array_equal(archive["dates"], dates[query])
                    np.testing.assert_allclose(baseline, archive["pred"], atol=1e-6, rtol=0)
            else:
                rows = official - start
                aggregate[name].append((baseline[rows], reloaded[rows], y[official], dates[official]))
            samples = np.tile(official[np.linspace(0, len(official)-1, 16, dtype=int)], 4)
            latencies = []
            stages = []
            for i in samples:
                first = np.searchsorted(index, index[i] + lags[0])
                tick = perf_counter()
                value = infer(model, arrays, lags, x[first:i+1], dates[first:i+1], i-first, 1, stages)
                latencies.append(1000 * (perf_counter() - tick))
                np.testing.assert_allclose(value[0], reloaded[i-start], atol=5e-5, rtol=0)
            stats = read(path / "report.json")
            results[name] = dict(
                paired=compare(baseline, reloaded, y[query], dates[query]),
                intense=wind_diagnostics(reloaded[official-start], y[official], threshold),
                batch1_ms_p50_p95=np.percentile(latencies[16:], [50, 95]).tolist(),
                preprocessing_and_reconstruction_ms_p50_p95=np.percentile(stages[16:], [50, 95], axis=0)[:, 0].tolist(),
                network_and_residual_decode_ms_p50_p95=np.percentile(stages[16:], [50, 95], axis=0)[:, 1].tolist(),
                load_ms=load_ms, selection=read(path / "selection.json"), refit=stats,
                peak_process_ram_bytes=peak_ram())
            if name != "E04":
                control = results["E04"]
                relative_wind = (np.asarray(results[name]["intense"]["rmse"])
                                 / np.asarray(control["intense"]["rmse"]) - 1)
                gates[name][fold] = dict(
                    intense_wind_relative_rmse=relative_wind.tolist(),
                    intense_wind_pass=bool((relative_wind <= .01).all()),
                    batch1_latency_ratio=(np.asarray(results[name]["batch1_ms_p50_p95"])
                                          / control["batch1_ms_p50_p95"]).tolist(),
                    bundle_byte_ratio=stats["bundle_bytes"] / control["refit"]["bundle_bytes"])
                results[name]["controls"] = {key: compare(value, reloaded, truth, times)
                                             for key, value in controls.items()}
                mixtures = {}
                for key, channels in (("RH", slice(0, 1)), ("T", slice(1, 2)),
                                      ("U", slice(2, 3)), ("V", slice(3, 4))):
                    mixed = m00.copy()
                    mixed[~midnight, ..., channels] = (.75 * sk[~midnight, ..., channels]
                                                       + .25 * reloaded[~midnight, ..., channels])
                    mixtures[key] = compare(m00, mixed, truth, times)
                results[name]["fixed_25_percent_mixtures"] = mixtures
        write(args.out / f"{fold}.json", results)
    pooled = {}
    for name, parts in aggregate.items():
        base, pred, truth, times = (np.concatenate(series) for series in zip(*parts))
        intervals = {days: bootstrap(base, pred, truth, times, days) for days in (1, 3, 5)}
        pooled[name] = dict(metrics=compare(base, pred, truth, times),
                            ci95=intervals, skill_margin_pass=bool(intervals[3][0] > -.002),
                            intense_wind_pass=all(row["intense_wind_pass"] for row in gates[name].values()),
                            cost_and_wind_by_fold=gates[name])
    write(args.out / "F2-F3.json", pooled)


if __name__ == "__main__":
    main()
