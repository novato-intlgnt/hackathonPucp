"""Compare five fixed RAL weights and spatial spectra on development F2/F3."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session11 import parity
from phase08b_session13 import ROOT, audit, load_fit, p, predictions, read, transfer, write
from phase08c_exposure import wind_scores
from phase08c_selection import score


def spectrum(pred, target):
    # Separate the domain mean and use the same orthonormal transform on both fields.
    a = np.fft.fft2(pred.astype(np.float64), axes=(1, 2), norm="ortho")
    b = np.fft.fft2(target.astype(np.float64), axes=(1, 2), norm="ortho")
    n, m = pred.shape[1:3]
    freq = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(m))
    edges = (0, 1 / 16, 1 / 8, 1 / 4, np.inf)
    masks = [freq == 0] + [(freq > 0) & (freq >= lo) & (freq < hi)
                          for lo, hi in zip(edges, edges[1:])]
    error = a - b
    report = []
    for mask in masks:
        ap, bp, ep = (np.mean(np.sum(np.abs(z[:, mask]) ** 2, axis=1), axis=0) / (n * m)
                      for z in (a, b, error))
        cross = np.mean(np.sum((a[:, mask] * b[:, mask].conj()).real, axis=1), axis=0) / (n * m)
        np.testing.assert_allclose(ep, ap + bp - 2 * cross, atol=1e-8, rtol=1e-7)
        report.append(dict(prediction_power=ap.tolist(), target_power=bp.tolist(),
                           error_power=ep.tolist(), cospectrum=cross.tolist(),
                           normalized_cospectrum=(cross / np.sqrt(ap * bp)).tolist()))
    np.testing.assert_allclose(sum(np.array(row["error_power"]) for row in report),
                               np.mean((pred.astype(float) - target) ** 2, axis=(0, 1, 2)))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    start = perf_counter()
    runs, data = ROOT / ".local-runs", ROOT / "data"
    hashes = read(ROOT / "experiments/configs/phase08b_production_v2.json")["input_sha256"]
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == hashes[name]
    x, y, dates, grid = load_fit(data, False)
    development = dates < "2024061600"
    x, y, dates = x[development], y[development], dates[development]
    args.out.mkdir()
    aggregates = []
    for fold in ("F2", "F3"):
        fit, outer = p.fold_masks(dates, fold)
        times, truth = dates[outer], y[outer]
        _, fields, _ = predictions(runs, fold, times, truth)
        sk = fields["SK02-replace"]
        z06 = transfer(x, y, dates, grid, fit, outer, sk)
        keep = p.utc_hour(times) % 3 == 0
        times, truth, sk, z06 = (value[keep] for value in (times, truth, sk, z06))
        zero = p.utc_hour(times) == 0

        def finalize(field):
            result = field.copy()
            result[..., 0] = result[..., 0].clip(0, 100)
            result[zero] = z06[zero]
            np.testing.assert_array_equal(result[zero], z06[zero])
            assert np.isfinite(result).all()
            return result

        ral = {}
        for name in ("C02", "C03"):
            for seed in (0, 1):
                folder = runs / f"phase08c-{name}-{fold}-cpu-s{seed}"
                with np.load(folder / "outer.npz") as archive:
                    np.testing.assert_array_equal(archive["dates"], dates[outer])
                    ral[name, seed] = archive["prediction"][keep]
                parity(p.metrics(ral[name, seed], truth, times), read(folder / f"{fold}.json")["metrics"])

        a, b, c, d = (ral[name, seed] for name, seed in (("C02", 0), ("C02", 1), ("C03", 0), ("C03", 1)))
        mean_c02, mean_c03 = (a + b) * .5, (c + d) * .5
        ms2 = finalize(.75 * sk + .125 * mean_c02 + .125 * mean_c03)
        legacy = finalize(.75 * sk + .0625 * (a + b) + .0625 * (c + d))
        np.testing.assert_array_equal(ms2, legacy)
        direct = finalize(.75 * sk + .0625 * a + .0625 * b + .0625 * c + .0625 * d)
        np.testing.assert_allclose(ms2, direct, atol=1e-4, rtol=0)
        archived = read(runs / "phase08c-session6-selection" / f"{fold}.json")["seeds"]["MS0"]
        assert abs(p.metrics(ms2, truth, times)["skill"] - archived["skill"]) < 1e-12
        variants = {"M03": finalize(.75 * sk + .125 * a + .125 * c),
                    "M02": finalize(.75 * sk + .25 * c)}
        frozen = read(runs / "phase08c-session5-mixes-F2F3" / f"{fold}.json")["clipped_blends"]
        for name, field in variants.items():
            parity(p.metrics(field, truth, times), frozen[name])
        for weight in (.25, .35, .50, .75, 1.):
            for family, left, right in (("original", a, c), ("seed_mean", mean_c02, mean_c03)):
                variants[f"{family}/{weight:.2f}"] = finalize(
                    (1 - weight) * sk + (weight / 2) * left + (weight / 2) * right)
        fit_official = fit & (p.utc_hour(dates) % 3 == 0)
        threshold = np.quantile(np.linalg.norm(y[fit_official, ..., 2:], axis=-1), .9)
        report = {
            "ms2_direct_max_abs": float(np.max(np.abs(ms2 - direct))),
            "weights": {name: score(variants["M03"], field, truth, times)
                        | {"wind": wind_scores(field[..., 2:], truth[..., 2:], threshold)}
                        for name, field in variants.items()},
            "spectra": {name: {"00": spectrum(field[zero], truth[zero]),
                               "other": spectrum(field[~zero], truth[~zero])}
                        for name, field in {"M03": variants["M03"], "SK02": sk, "C02": a, "C03": c}.items()}}
        write(args.out / f"{fold}.json", report)
        aggregates.append((variants, truth, times))
    (a, ya, ta), (b, yb, tb) = aggregates
    truth, times = np.concatenate([ya, yb]), np.concatenate([ta, tb])
    base = np.concatenate([a["M03"], b["M03"]])
    write(args.out / "F2-F3.json", {"seconds": perf_counter() - start,
          "weights": {name: score(base, np.concatenate([a[name], b[name]]), truth, times) for name in a}})


if __name__ == "__main__":
    main()
