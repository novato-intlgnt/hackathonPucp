"""Paired A02 baseline-only neural pilot on official development prefixes."""

import argparse
import json
from pathlib import Path
from shutil import copyfile
from time import perf_counter
from types import SimpleNamespace

import numpy as np
import torch

from phase08b_multiscale import slow_component
from phase08b_refit import fit_predict
from phase08b_session7 import ROOT, audit, load_fit, p, peak_ram, read, seasonal_fit, write
from phase08b_session8 import load_field
from phase08b_session9 import compare


def a02_baseline(x, y, dates, grid, n, cutoff):
    fitted, _ = seasonal_fit(x[:n], y[:n], dates[:n], grid, cutoff, "half15")
    hours = p.utc_hour(dates)
    anomaly = x - fitted.gfs_climate[hours]
    slow, supported, _, _ = slow_component(anomaly, dates, 3)
    assert not supported[:np.searchsorted(p.hourly_index(dates), p.hourly_index(dates)[0] + 72)].any()
    assert not np.any(slow[~supported])
    climate = fitted.wrf_climate[hours]
    s = p.interpolate(slow, grid)
    a = p.interpolate(anomaly - slow, grid)
    np.testing.assert_allclose(climate + s + a, fitted.baseline(x, dates), rtol=0, atol=4e-5)
    components = np.stack((s[:n] / p.REF, a[:n] / p.REF), axis=-1)
    target = (y[:n] - climate[:n]) / p.REF
    coef = np.stack([np.linalg.lstsq(components[..., v, :].reshape(-1, 2),
                                    target[..., v].ravel(), rcond=None)[0] for v in range(4)])
    base = (climate + s * coef[:, 0] + a * coef[:, 1]).astype(np.float32)

    def baseline(raw, times):
        np.testing.assert_array_equal(times, dates)
        if raw.shape != x.shape:
            raise ValueError("A02 baseline must use the same fitting and evaluation rows")
        return base

    inputs = SimpleNamespace(x_scaling=fitted.x_scaling, wrf_climate=fitted.wrf_climate,
                             residual_scaling=p.Scaling.fit(y[:n] - base[:n]), baseline=baseline)
    return inputs, base[n:], dict(coef=coef.tolist(), prefix_hours=int(n),
                                 supported_fit=int(supported[:n].sum()),
                                 supported_eval=int(supported[n:].sum()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fold", choices=("F1", "F2", "F3"), default="F2")
    parser.add_argument("--selection-from", type=Path)
    args = parser.parse_args()
    tick = perf_counter()
    cfg = read(ROOT / "experiments/configs/phase08b_neural.json")
    torch.set_num_threads(cfg["threads"])
    hashes = read(ROOT / "experiments/configs/phase08b_production.json")["input_sha256"]
    data = ROOT / "data"
    actual = {name: audit.inventory(data / name)["sha256"] for name in ("train.npz", "static.npz")}
    assert actual == {name: hashes[name] for name in actual}
    x, y, dates, grid = load_fit(data, False)
    assert dates[-1] < audit.CUTS["Final"][0]
    start, end = audit.CUTS[args.fold]
    inner = cfg["inner_start"][args.fold]
    opts = SimpleNamespace(seed=0, device="cpu")
    args.out.mkdir(parents=True, exist_ok=False)
    record = dict(fold=args.fold, seed=opts.seed, device=opts.device, hashes=actual,
                  training_config=cfg, slow_days=3, control="S02", stages={})
    saved = ROOT / ".local-runs"
    statistics = read(saved / "phase08b-session8/multiscale-half15.json")
    n, stop = np.searchsorted(dates, [start, end])
    control_path = saved / "phase08b-session7-neural" / args.fold / "S02"
    control = load_field(control_path / "outer.npz", dates[n:stop])
    np.testing.assert_allclose(p.metrics(control, y[n:stop], dates[n:stop])["skill"],
                               read(control_path / "refit.json")["metrics"]["official"]["skill"],
                               rtol=0, atol=1e-7)
    fitted, statistical, diagnostics = a02_baseline(x[:stop], y[:n], dates[:stop], grid, n, start)
    score = p.metrics(statistical, y[n:stop], dates[n:stop])["skill"]
    np.testing.assert_allclose(score, statistics[args.fold]["metrics"]["A02-3d"]["skill"],
                               rtol=0, atol=1e-7)
    i = np.searchsorted(dates, inner)
    selection, _, selection_info = a02_baseline(x[:n], y[:i], dates[:n], grid, i, inner)
    if args.selection_from:
        archive = read(args.selection_from / "selection.json")
        cost = archive.pop("stages")["selection"]
        if archive != {key: value for key, value in record.items() if key != "stages"}:
            raise ValueError("Archived selection metadata does not match")
        np.testing.assert_allclose(cost["coef"], selection_info["coef"], atol=1e-12, rtol=0)
        log = args.selection_from / "selection.jsonl"
        rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        if ([row["epoch"] for row in rows] != list(range(1, cfg["epochs"] + 1))
                or not all(np.isfinite(row["inner_skill"]) for row in rows)):
            raise ValueError("Archived selection must contain all configured epochs")
        best = max(rows, key=lambda row: row["inner_skill"])
        assert best["epoch"] == cost["selected_epoch"] and best["inner_skill"] == cost["inner_skill"]
        copyfile(log, args.out / "selection.jsonl")
        record["selection_source"] = str(args.selection_from)
    else:
        _, _, cost = fit_predict("E04", x[:i], y[:i], dates[:i], x[i:n], dates[i:n],
                                  grid, opts, cfg, args.out / "selection.jsonl", monitor=y[i:n],
                                  fitted_override=selection)
    record["stages"]["selection"] = cost | selection_info
    epoch = cost["selected_epoch"]
    write(args.out / "selection.json", record)
    print(args.fold, "selected", epoch, flush=True)
    field, _, cost = fit_predict("E04", x[:n], y[:n], dates[:n], x[n:stop], dates[n:stop],
                                  grid, opts, cfg, args.out / "refit.jsonl", epochs=epoch,
                                  fitted_override=fitted)
    times = dates[n:stop]
    official = p.utc_hour(times) % 3 == 0
    expected = {"F1": 207, "F2": 239, "F3": 120}
    assert official.sum() == expected[args.fold]
    record["stages"]["refit"] = dict(**cost, **diagnostics)
    record["statistical_skill"] = score
    record["paired"] = compare(field[official], control[official], y[n:stop][official], times[official], True)
    record["control_metrics"] = p.metrics(control, y[n:stop], times)
    record["control_sha256"] = audit.inventory(control_path / "outer.npz")["sha256"]
    record.update(seconds=perf_counter() - tick, peak_ram_bytes=peak_ram())
    np.savez(args.out / "outer.npz", dates=times, pred=field)
    write(args.out / "results.json", record)


if __name__ == "__main__":
    main()
