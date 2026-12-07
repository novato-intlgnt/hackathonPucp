"""Development-only slow/fast controls using strictly earlier official GFS."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session7 import ROOT, audit, load_fit, p, read, seasonal_fit, write
from phase08b_session8 import evaluate


def slow_component(anomaly, dates, days):
    index = p.hourly_index(dates)
    hours = p.utc_hour(dates)
    slow = np.zeros_like(anomaly)
    count = np.zeros(len(dates), dtype=int)
    age = np.full(len(dates), -1, dtype=int)
    for hour in range(24):
        rows = np.flatnonzero(hours == hour)
        history = index[rows]
        for position, row in enumerate(rows):
            lo = np.searchsorted(history, index[row] - days*24)
            previous = rows[lo:position]
            count[row] = len(previous)
            if len(previous):
                age[row] = index[row] - index[previous[-1]]
            if index[row] - index[0] >= days*24 and count[row] >= (days+1)//2 and 0 < age[row] <= 48:
                slow[row] = anomaly[previous].mean(axis=0)
    supported = ((index - index[0] >= days*24) & (count >= (days+1)//2)
                 & (age > 0) & (age <= 48))
    return slow, supported, count, age


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--confirm-half15", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    dates_probe = np.array(["2026010100", "2026010200", "2026010300", "2026010400", "2026010700"])
    slow, supported, _, _ = slow_component(np.array([2., 4., 6., 500., 900.]), dates_probe, 3)
    np.testing.assert_array_equal(supported, [False, False, False, True, False])
    np.testing.assert_allclose(slow, [0, 0, 0, 4, 0])
    data = ROOT / "data"
    config = read(ROOT / "experiments/configs/phase08b_production.json")
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == config["input_sha256"][name]
    x, y, dates, grid = load_fit(data, False)
    report = {}
    for fold in ("F1", "F2", "F3"):
        tick = perf_counter()
        start, end = audit.CUTS[fold]
        n, stop = np.searchsorted(dates, [start, end])
        t = dates[:stop]
        times = t[n:]
        design = "half15" if args.confirm_half15 else "original"
        fitted, _ = seasonal_fit(x[:n], y[:n], t[:n], grid, start, design)
        base = fitted.baseline(x[:stop], t)
        hours = p.utc_hour(t)
        anomaly = x[:stop] - fitted.gfs_climate[hours]
        climatology = fitted.wrf_climate[hours]
        target = (y[:n] - climatology[:n]) / p.REF
        direct = (base[:n] - climatology[:n]) / p.REF
        slope = (direct * target).sum(axis=(0, 1, 2)) / np.square(direct).sum(axis=(0, 1, 2))
        models = {"A00": base[n:], "A00-calibrated": climatology[n:] + (base[n:] - climatology[n:]) * slope}
        diagnostics = {}
        for days in ((3,) if args.confirm_half15 else (3, 7, 14)):
            slow, supported, count, age = slow_component(anomaly, t, days)
            s = p.interpolate(slow, grid)
            a = p.interpolate(anomaly - slow, grid)
            np.testing.assert_allclose(climatology + s + a, base, rtol=0, atol=4e-5)
            components = np.stack((s / p.REF, a / p.REF), axis=-1)
            fit_design = components[:n]
            coefficients = {}
            for shared, name in ((True, "A01"), (False, "A02")):
                if shared:
                    coef = np.linalg.lstsq(fit_design.reshape(-1, 2), target.ravel(), rcond=None)[0]
                else:
                    coef = np.stack([np.linalg.lstsq(fit_design[..., v, :].reshape(-1, 2),
                                                    target[..., v].ravel(), rcond=None)[0] for v in range(4)])
                models[f"{name}-{days}d"] = climatology[n:] + s[n:] * coef[..., 0] + a[n:] * coef[..., 1]
                coefficients[name] = coef.tolist()
            diagnostics[str(days)] = dict(coefficients=coefficients,
                fit_supported=int(supported[:n].sum()),
                coverage_utc={str(h): dict(total=int(rows.sum()), supported=int(supported[n:][rows].sum()),
                    count=count[n:][rows].tolist(), last_age_hours=age[n:][rows].tolist())
                    for h in range(24) if (rows := hours[n:] == h).any()},
                component_rms_utc={str(h): np.sqrt(np.square(components[n:][rows]).mean((0, 1, 2))).tolist()
                    for h in range(24) if (rows := hours[n:] == h).any()})
        official = p.utc_hour(times) % 3 == 0
        fields = {k: v[official] for k, v in models.items()}
        by_variable = {k: v for k, v in fields.items() if k == "A00-calibrated" or k.startswith("A02")}
        report[fold] = dict(metrics=evaluate(fields, "A00", times[official], y[n:stop][official]),
                            against_calibration=evaluate(by_variable, "A00-calibrated", times[official],
                                                         y[n:stop][official]),
                            calibration_slope=slope.tolist(), diagnostics=diagnostics, seconds=perf_counter()-tick)
    report["seconds"] = perf_counter() - started
    args.out.parent.mkdir(parents=True, exist_ok=True)
    write(args.out, report)


if __name__ == "__main__":
    main()
