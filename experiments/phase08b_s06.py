"""Paired E04 fits with frozen or causal half15 training references."""

import argparse
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

from phase08b_refit import fit_predict
from phase08b_session7 import (ROOT, audit, causal_baseline, causal_training, errors,
                               load_fit, p, read, seasonal_fit, write)
from phase08b_session8 import evaluate


def run(out, fold, x, y, dates, grid, cfg):
    opts = SimpleNamespace(seed=0, device="cuda" if torch.cuda.is_available() else "cpu")
    start, end = audit.CUTS[fold]
    out.mkdir(parents=True, exist_ok=False)
    epoch = {"S06-control": None, "S06": None}
    outputs = {}
    for stage, cut, stop in (("selection", cfg["inner_start"][fold], start), ("refit", start, end)):
        n, count = np.searchsorted(dates, [cut, stop])
        clean, rows, observed = causal_training(x[:n], y[:n], dates[:n], grid)
        fitted, _ = seasonal_fit(x[:n][clean], y[:n][clean], dates[:n][clean], grid, cut, "half15")
        fixed = fitted.baseline(x[rows], dates[rows])
        causal = causal_baseline(y[:n], dates[:n], clean, rows, observed, "half15").astype(fixed.dtype)
        times, truth = dates[n:count], y[n:count]
        for name, train_base in (("S06-control", fixed), ("S06", causal)):
            residual = y[rows] - train_base
            prep = replace(fitted, residual_scaling=p.Scaling.fit(residual))
            pred, _, cost = fit_predict("E04", x[rows], y[rows], dates[rows], x[n:count], times,
                                        grid, opts, cfg, out / f"{name}-{stage}.jsonl",
                                        epochs=epoch[name], monitor=truth if stage == "selection" else None,
                                        fitted_override=prep, train_baseline=train_base)
            if stage == "selection":
                epoch[name] = cost["selected_epoch"]
            else:
                np.savez(out / f"{name}-outer.npz", dates=times, pred=pred)
                outputs[name] = pred
            write(out / f"{name}-{stage}.json", cost | dict(selected_epoch=epoch[name]))
        write(out / f"{stage}-design.json", dict(rows=dates[rows].tolist(), cut=str(cut), stop=str(stop),
              warmup_days=14, duplicates_excluded=int((~clean).sum()), device=opts.device,
              causal_minus_frozen=errors(causal.astype(float)-fixed)))
    official = p.utc_hour(times) % 3 == 0
    write(out / "results.json", evaluate({k: v[official] for k, v in outputs.items()},
                                         "S06-control", times[official], truth[official]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fold", choices=("F1", "F2", "F3"), required=True)
    args = parser.parse_args()
    torch.set_num_threads(4)
    data = ROOT / "data"
    cfg = read(ROOT / "experiments/configs/phase08b_production.json")
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == cfg["input_sha256"][name]
    run(args.out / args.fold, args.fold, *load_fit(data, False),
        read(ROOT / "experiments/configs/phase08b_neural.json"))
