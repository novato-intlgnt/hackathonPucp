"""Profile the marginal cost of the frozen RAL blends on development data."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch.utils.data import default_collate

from phase08b_session13 import ROOT, p, predictions, transfer, write
from phase08c import load_bundle
from phase08c_exposure import inputs


@torch.inference_mode()
def predict(bundle, x, dates):
    task, fitted, model = bundle
    dataset = task.dataset(fitted)(x, dates, slopes=True)
    batch = default_collate([dataset[len(dates) - 1]])
    residual = model(batch)[:, task.center].permute(0, 2, 3, 1).numpy()
    baseline = batch["baseline"].permute(0, 2, 3, 1).numpy()
    return (baseline + residual * fitted.residual_scaling.std
            + fitted.residual_scaling.mean)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    x, y, dates, grid = inputs()
    indices = p.hourly_index(dates)
    runs = ROOT / ".local-runs"
    args.out.mkdir(parents=True)
    for fold in ("F2", "F3"):
        fit, outer = p.fold_masks(dates, fold)
        times, truth = dates[outer], y[outer]
        _, fields, _ = predictions(runs, fold, times, truth)
        sk02 = fields["SK02-replace"]
        z06 = transfer(x, y, dates, grid, fit, outer, sk02)
        offset = np.flatnonzero(outer)[0]
        by_model = []
        for name in ("C02", "C03"):
            folder = runs / f"phase08c-{name}-{fold}-cpu-s0"
            tick = perf_counter()
            bundle = load_bundle(folder)
            load_ms = (perf_counter() - tick) * 1000
            with np.load(folder / "outer.npz", allow_pickle=False) as saved:
                np.testing.assert_array_equal(saved["dates"], times)
                by_model.append((bundle, saved["prediction"], load_ms))
        rows = np.flatnonzero(p.utc_hour(times) % 3 == 0)
        selected = rows[np.linspace(0, len(rows) - 1, 24, dtype=int)]
        results = {}
        for name, weights in (("M01", (.25, 0)), ("M02", (0, .25)), ("M03", (.125, .125))):
            latency = []
            for row in np.tile(selected, 4):
                i = offset + row
                first = np.searchsorted(indices, indices[i] - 2)
                is_midnight = p.utc_hour(times[row:row+1])[0] == 0
                expected = (z06[row].copy() if is_midnight else
                            .75 * sk02[row] + sum(weight * saved[row]
                                                  for weight, (_, saved, _) in zip(weights, by_model)
                                                  if weight))
                tick = perf_counter()
                if is_midnight:
                    combined = z06[row].copy()
                else:
                    combined = sk02[row] * .75
                    for weight, (bundle, _, _) in zip(weights, by_model):
                        if weight:
                            value = predict(bundle, x[first:i+1], dates[first:i+1])
                            value[..., 0] = value[..., 0].clip(0, 100)
                            combined += weight * value
                combined[..., 0] = combined[..., 0].clip(0, 100)
                latency.append(1000 * (perf_counter() - tick))
                expected[..., 0] = expected[..., 0].clip(0, 100)
                np.testing.assert_allclose(combined, expected, atol=1e-4, rtol=0)
            midnight = p.utc_hour(times[np.tile(selected, 3)]) == 0
            results[name] = dict(non_midnight_ms_p50_p95=np.percentile(np.asarray(latency[24:])[~midnight],
                                                                        [50, 95]).tolist(),
                                 midnight_rows=int(midnight.sum()), timed_rows=len(midnight),
                                 load_ms=sum(item[2] for weight, item in zip(weights, by_model) if weight))
        write(args.out / f"{fold}.json", results)


if __name__ == "__main__":
    main()
