"""Diagnose integer translations on the common interior of development F2/F3."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session11 import parity
from phase08b_session13 import ROOT, audit, load_fit, p, predictions, read, transfer, write
from phase08c_exposure import wind_scores
from phase08c_sprint import spectrum

SHIFTS = [(0, 0)] + [(i, j) for i in range(-2, 3) for j in range(-2, 3) if i or j]


def crop(field, dy=0, dx=0):
    return field[:, 2-dy:field.shape[1]-2-dy, 2-dx:field.shape[2]-2-dx]


def diagnose(field, truth, flow, zero, learned=None):
    valid = np.isfinite(truth).all(axis=-1)
    for shift in SHIFTS:
        valid &= np.isfinite(crop(field, *shift)).all(axis=-1)
    if not valid.all():
        raise ValueError("Incomplete common support for spatial FFT")

    def costs(shift):
        sample = crop(field, *shift).astype(float)
        error = ((sample - truth) ** 2).mean(axis=(1, 2))
        a = sample - sample.mean(axis=(1, 2), keepdims=True)
        b = truth - truth.mean(axis=(1, 2), keepdims=True)
        norm = np.sqrt((a*a).sum(axis=(1, 2)) * (b*b).sum(axis=(1, 2)))
        corr = np.divide((a*b).sum(axis=(1, 2)), norm, out=np.zeros_like(norm), where=norm > 0)
        return error, corr

    mse, corr = map(np.stack, zip(*(costs(s) for s in SHIFTS)))
    vector = mse.mean(axis=-1)
    oracle = vector.argmin(axis=0)
    oracle[zero] = 0  # retain the actual midnight policy
    ix = np.arange(len(truth))
    shifts = np.asarray(SHIFTS)
    moved = np.stack([crop(field[i:i+1], *shifts[k])[0] for i, k in enumerate(oracle)])
    by_band = {}
    for name, array in [('base', crop(field)), ('oracle', moved)]:
        by_band[name] = []
        for band in spectrum(array, truth):
            a, b, c = (np.asarray(band[k]) for k in ('prediction_power', 'target_power', 'cospectrum'))
            by_band[name].append(band | dict(amplitude_mse=((np.sqrt(a)-np.sqrt(b))**2).tolist(),
                                             phase_mismatch_mse=(2*(np.sqrt(a*b)-c)).tolist()))
    # Quadrants of GFS domain-mean transport, with a neutral category for calm.
    sector = np.where(np.linalg.norm(flow, axis=1) < .5, 4,
                      (np.floor((np.arctan2(flow[:, 1], flow[:, 0]) + np.pi/4) / (np.pi/2)) % 4).astype(int))
    choice = {}
    for group in range(5):
        rows = (sector == group) & ~zero
        choice[group] = int(vector[:, rows].mean(axis=1).argmin()) if rows.any() else 0
    operational = np.array([learned[str(k)] for k in sector]) if learned else np.zeros_like(ix)
    operational[zero] = 0
    return dict(hours=len(ix), midnight=int(zero.sum()), cells_per_hour=int(valid[0].sum()),
                rmse_base=np.sqrt(mse[0].mean(axis=0)).tolist(),
                rmse_oracle=np.sqrt(mse[oracle, ix].mean(axis=0)).tolist(),
                rmse_f2_flow_rule=np.sqrt(mse[operational, ix].mean(axis=0)).tolist() if learned else None,
                cross_correlation_by_shift=corr.mean(axis=1).tolist(),
                oracle_histogram=np.bincount(oracle, minlength=len(SHIFTS)).tolist(),
                oracle_histogram_by_gfs_sector=[np.bincount(oracle[(sector == k) & ~zero], minlength=len(SHIFTS)).tolist() for k in range(5)],
                flow_rule=choice, bands=by_band)


def main(out):
    start = perf_counter()
    runs, data = ROOT / ".local-runs", ROOT / "data"
    hashes = read(ROOT / "experiments/configs/phase08b_production_v2.json")["input_sha256"]
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == hashes[name]
    x, y, dates, grid = load_fit(data, False)
    dev = dates < "2024061600"
    x, y, dates = x[dev], y[dev], dates[dev]
    out.mkdir()
    previous = {}
    for fold in ("F2", "F3"):
        fit, outer = p.fold_masks(dates, fold)
        times, truth = dates[outer], y[outer]
        _, fields, _ = predictions(runs, fold, times, truth)
        sk = fields["SK02-replace"]
        zero = p.utc_hour(times) == 0
        keep = p.utc_hour(times) % 3 == 0
        members = {"SK02": sk}
        for name in ("C02", "C03"):
            with np.load(runs / f"phase08c-{name}-{fold}-cpu-s0" / "outer.npz") as saved:
                np.testing.assert_array_equal(saved["dates"], times)
                members[name] = saved["prediction"]
        m03 = .75*sk + .125*members["C02"] + .125*members["C03"]
        m03[..., 0] = m03[..., 0].clip(0, 100)
        members["M03"] = transfer(x, y, dates, grid, fit, outer, m03)
        frozen = read(runs / "phase08c-session5-mixes-F2F3" / f"{fold}.json")
        parity(p.metrics(members["M03"][keep], truth[keep], times[keep]), frozen["clipped_blends"]["M03"])
        flow = x[outer][keep, ..., 2:].mean(axis=(1, 2))
        if previous:
            assert previous["last"] < times[keep][0]
        report = {name: diagnose(field[keep, ..., 2:], crop(truth[keep, ..., 2:]), flow,
                                 zero[keep] if name == "M03" else np.zeros(keep.sum(), dtype=bool),
                                 previous.get("fields", {}).get(name, {}).get("flow_rule"))
                  for name, field in members.items()}
        threshold = float(np.quantile(np.linalg.norm(y[fit, ..., 2:], axis=-1), .90))
        for name, field in members.items():
            report[name]["wind"] = wind_scores(field[keep, ..., 2:], truth[keep, ..., 2:], threshold)
            before = np.square(report[name]["rmse_base"]).sum()
            after = np.square(report[name]["rmse_oracle"]).sum()
            report[name]["rigid_oracle_fraction"] = float((before - after) / before) if before else 0.
        write(out / f"{fold}.json", dict(shifts=SHIFTS, first=times[keep][0], last=times[keep][-1],
                                        wind_p90_fit=threshold, seconds=perf_counter()-start, fields=report))
        previous = read(out / f"{fold}.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    main(parser.parse_args().out)
