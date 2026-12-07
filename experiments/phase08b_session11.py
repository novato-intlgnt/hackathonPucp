"""Development-only 00 UTC substitutions and one regional RH contrast."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session5 import wind_diagnostics
from phase08b_session8 import load_field
from phase08b_session9 import AUX, THERMO, bootstrap
from phase08b_session10 import (
    FOLDS, FULL, RIDGE, ROOT, VARS, audit, bootstrap_weights, by_hour, check,
    design, evaluation, fit, load_fit, p, peak_ram, predictions, read, smooth,
    statistics, weather, write,
)


def midnight_mix(control, field, midnight, weight):
    pred = control.copy()
    pred[midnight, ..., 2:] = ((1 - weight) * control[midnight, ..., 2:]
                               + weight * field[midnight, ..., 2:])
    return pred


def convex_weight(control, baseline, truth):
    direction = baseline.astype(float) - control
    product = (direction * (truth.astype(float) - control)).sum((0, 1, 2))
    energy = np.square(direction).sum((0, 1, 2))
    return np.clip(np.divide(product, energy, out=np.zeros_like(product),
                             where=energy > 0), 0, 1)


def parity(actual, historical):
    for key in ("skill", "rmse", "bias"):
        np.testing.assert_allclose(actual[key], historical[key], atol=1e-7, rtol=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    tick = perf_counter()
    check()
    v = np.zeros((1, 1, 1, 2))
    np.testing.assert_array_equal(convex_weight(v, v + 1, v + [.25, 2]), [.25, 1])
    np.testing.assert_array_equal(convex_weight(v, v, v), [0, 0])

    runs, data = ROOT / ".local-runs", ROOT / "data"
    cfg = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    submission = read(ROOT / "experiments/submissions.json")
    frozen = {}
    for item in submission["submissions"]:
        if item["candidate_id"] in ("B-variable-UV8-UTC", "UV8-UTC-SK02"):
            sha = audit.inventory(ROOT / item["csv"])["sha256"]
            assert sha == item["csv_sha256"]
            frozen[item["candidate_id"]] = sha
    assert len(frozen) == 2
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == cfg["input_sha256"][name]
    x, y, dates, grid = load_fit(data, False)
    assert dates[-1] < audit.CUTS["Final"][0]
    p.check_grid(grid)
    p.hourly_index(dates)
    lat, lon = np.meshgrid(grid["gfs_lats"], grid["gfs_lons"], indexing="ij")
    dst_lat, dst_lon = np.meshgrid(grid["wrf_lats"], grid["wrf_lons"], indexing="ij")
    ramp = np.stack((lat, lon, np.ones_like(lat), lat * lon), axis=-1)[None]
    np.testing.assert_allclose(p.interpolate(ramp, grid)[0],
        np.stack((dst_lat, dst_lon, np.ones_like(dst_lat), dst_lat * dst_lon), axis=-1),
        atol=2e-4, rtol=0)
    last_weight, last_fold, history, report = None, None, [], {}
    for fold, expected in zip(FOLDS, (207, 239, 120)):
        started = perf_counter()
        start, end = audit.CUTS[fold]
        prefix, outer = p.fold_masks(dates, fold)
        raw, truth, times = x[outer], y[outer], dates[outer]
        utc = p.utc_hour(times)
        official = utc % 3 == 0
        midnight = utc == 0
        assert official.sum() == expected and np.isfinite(raw).all() and np.isfinite(truth).all()
        assert all(p.supervision(times, truth, "D0").ravel())
        for field in (raw, truth):
            assert np.all((field[..., 0] >= 0) & (field[..., 0] <= 100))
            assert np.all((field[..., 1] > 180) & (field[..., 1] < 340))
        old = read(runs / "phase08b-session9-verified" / f"{fold}.json")
        previous = read(runs / "phase08b-session10-report" / f"{fold}.json")
        for name in (*FULL, "W01", "W02"):
            path = runs / "phase08b-s3" / fold / name / "outer.npz"
            sha = audit.inventory(path)["sha256"]
            assert sha == cfg["exterior"][fold][name]["outer.npz"] == old["archive_hashes"][name]
        reference, saved, core = predictions(runs, fold, times, truth)
        control = saved[reference]
        fields = {**core, **{k: saved[k] for k in (*AUX, "SK02-replace", reference)}}
        for name in THERMO:
            archive = runs / "phase08b-session8-thermo" / fold / name / "outer.npz"
            if archive.is_file():
                assert audit.inventory(archive)["sha256"] == old["archive_hashes"][name]
                fields[name] = load_field(archive, times)
        for name, field in fields.items():
            parity(p.metrics(field, truth, times), old["ranking"][name])
        for archive in sorted((runs / "phase08b-s3" / fold).glob("*/outer.npz")):
            if archive.parent.name not in fields:
                fields[archive.parent.name] = load_field(archive, times)
        sk = runs / "phase08b-session7" / f"{fold}.npz"
        assert audit.inventory(sk)["sha256"] == old["archive_hashes"]["SK01/SK02 archive"]
        for name in ("S01", "S02"):
            path = runs / "phase08b-session7-neural" / fold / name / "outer.npz"
            assert audit.inventory(path)["sha256"] == old["archive_hashes"][name]

        calibrated = p.FittedFold.fit(x, y, dates, grid, fold, baseline="anomaly_calibrated")
        anomaly = p.interpolate(raw - calibrated.gfs_climate[utc], grid)
        gfs = p.interpolate(raw, grid)
        climate = calibrated.wrf_climate[utc]
        original = climate + anomaly
        np.testing.assert_allclose(original, saved["Climate-original"], atol=1e-6, rtol=0)
        fields.update(GFS=gfs, WRF=truth, climate=climate, climate_anomaly=original,
                      anomaly_calibrated=calibrated.baseline(raw, times))
        fields.update({k: saved[k] for k in ("Climate-days30", "Climate-half15")})
        limits = p.hourly_index(np.array([start, end]))
        schedule = np.arange(*limits)
        hours = (schedule - limits[0] + int(start[-2:])) % 24
        observed = p.hourly_index(times)
        assert np.isin(observed, schedule).all()
        hourly = by_hour(fields, truth, times, [f"20000101{h:02}" for h in hours])
        for hour, entry in hourly.items():
            known = previous["utc"][hour]
            assert (entry["observed"], entry["expected"]) == (known["observed"], known["expected"])
            for name in ("GFS", "WRF", "climate_anomaly", reference):
                np.testing.assert_allclose(entry["fields"][name]["rmse"],
                                           known["fields"][name]["rmse"], atol=1e-6, rtol=0)
        del fields

        hour0, t, target = midnight[official], times[official], truth[official]
        base = control[official]
        threshold = np.quantile(np.hypot(y[prefix, ..., 2], y[prefix, ..., 3]), .9)
        score0 = p.metrics(base, target, t)["skill"]
        n = expected * 2450

        def score(pred):
            result = p.metrics(pred, target, t)
            assert result["count"] == [n] * 4
            midnight_result = p.metrics(pred[hour0], target[hour0], t[hour0])
            assert midnight_result["count"] == [int(hour0.sum()) * 2450] * 4
            ratio = (np.square(midnight_result["rmse"]) / np.square(result["rmse"])
                     * hour0.mean())
            return dict(**result, delta_skill=result["skill"] - score0,
                        midnight=midnight_result, midnight_sse_fraction=ratio.tolist(),
                        wind=wind_diagnostics(pred, target, threshold),
                        midnight_wind=wind_diagnostics(pred[hour0], target[hour0], threshold),
                        **{f"ci95_days{d}": bootstrap(base, pred, target, t, d) for d in (1, 3)})

        variants = {"Z00": score(base)}
        choices = {"Z01": (gfs, 1), "Z02": (original, 1), "Z03": (original, .5)}
        if last_weight is not None:
            choices["Z04"] = original, last_weight
        for name, (field, weight) in choices.items():
            begin = perf_counter()
            replacement = (p.interpolate(raw[midnight], grid) if name == "Z01" else
                           calibrated.baseline(raw[midnight], times[midnight], "anomaly"))
            midnight_field = np.empty_like(base)
            midnight_field[hour0] = replacement
            pred = midnight_mix(base, midnight_field, hour0, weight)
            elapsed = perf_counter() - begin
            np.testing.assert_array_equal(replacement, field[midnight])
            np.testing.assert_array_equal(pred[..., :2], base[..., :2])
            np.testing.assert_array_equal(pred[~hour0], base[~hour0])
            variants[name] = dict(**score(pred), weight=np.asarray(weight).tolist(),
                                  inference_ms=elapsed * 1000,
                                  fit_fold=last_fold if name == "Z04" else None)
        last_weight = convex_weight(control[midnight, ..., 2:], original[midnight, ..., 2:],
                                    truth[midnight, ..., 2:])
        last_fold = fold

        # Same standardized Ridge and centered spatial filter as session 10.
        active = official & ~midnight
        common = np.mean([core[k][official, ..., :1].astype(float) - target[..., :1]
                          for k in FULL], axis=0)
        regional = smooth(common, 8)
        rh_tick = perf_counter()
        basic = {f"GFS_{v}": gfs[active, ..., i] for i, v in enumerate(VARS)}
        basic.update({f"anomaly_{v}": anomaly[active, ..., i] for i, v in enumerate(VARS)})
        basic.update({f"UTC{i}": (utc[active] // 6 == i)[:, None, None] for i in range(1, 4)})
        features = {**basic, "DEM": grid["dem"], **weather(raw[active], gfs[active], grid)["thermo"]}
        cols = smooth(design(features, regional[~hour0].shape[:3]).reshape(
            *regional[~hour0].shape[:3], -1), 8).reshape(-1, len(features))
        rh = dict(fit_folds=list(report), features=list(features))
        if history:
            intercept, slopes, std = fit(history, RIDGE)
            correction = np.zeros_like(regional)
            correction[~hour0] = (intercept + cols @ slopes).reshape(regional[~hour0].shape)
            rh["feature_and_apply_ms"] = (perf_counter() - rh_tick) * 1000
            pred = base.copy()
            pred[~hour0, ..., :1] = base[~hour0, ..., :1] - correction[~hour0]
            np.testing.assert_array_equal(pred[..., 1:], base[..., 1:])
            np.testing.assert_array_equal(pred[hour0], base[hour0])
            weights = bootstrap_weights(t)
            rh.update(regional=evaluation(regional, correction, weights),
                      regional_active=evaluation(regional[~hour0], correction[~hour0],
                                                 bootstrap_weights(t[~hour0])),
                      ensemble_rh=evaluation(base[..., :1].astype(float) - target[..., :1],
                                             base[..., :1].astype(float) - pred[..., :1], weights),
                      reconstruction=score(pred), intercept=intercept.tolist(),
                      slopes=slopes.tolist(), standardized_slopes=std.tolist())
        history.append(statistics(cols, regional[~hour0].reshape(-1, 1)))
        report[fold] = dict(reference=reference, official_hours=expected, midnight_hours=int(midnight.sum()),
                            calendar_missing_hour_ids=np.setdiff1d(schedule, observed).tolist(),
                            calibrated_weights=calibrated.anomaly_weights.tolist(), hourly=hourly,
                            variants=variants, rh=rh, seconds=perf_counter()-started)
        write(args.out / f"{fold}.json", report[fold])
        print(fold, round(report[fold]["seconds"], 2), flush=True)
    write(args.out / "results.json", dict(folds=report, frozen_csv_sha256=frozen,
          seconds=perf_counter()-tick, peak_ram_bytes=peak_ram()))


if __name__ == "__main__":
    main()
