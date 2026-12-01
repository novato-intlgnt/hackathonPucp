"""Regenerate a local submission from a saved starter bundle."""

import argparse
import json
from pathlib import Path, PureWindowsPath
import subprocess

import numpy as np
import pandas as pd
import torch

from hackathonpucp import data_audit as audit, pipeline as p, starter_eval as starter

COLUMNS = ("id", *audit.VARS)
UNITS = dict(zip(audit.VARS, ("%", "K", "m/s", "m/s")))


def infer(bundle, x, times):
    model, arrays, config = bundle
    p.check_grid(arrays)
    p.check_fields(x, times, arrays)
    output = starter.predict(model, starter.prepare(x, times, arrays, config),
                             p.utc_hour(times), starter.fields(x, times, arrays, config),
                             arrays, "cpu", batch=config["prediction_batch"])
    if output.shape != (len(times), *arrays["dem"].shape, len(audit.VARS)) or not np.isfinite(output).all():
        raise ValueError("Invalid NHWC prediction")
    return output


def align(template, predictions, times):
    if tuple(template.columns) != COLUMNS or not template["id"].is_unique:
        raise ValueError("Unexpected template columns or repeated IDs")
    if predictions.ndim != 4 or predictions.shape[0] != len(times) or predictions.shape[-1] != len(audit.VARS):
        raise ValueError("Expected NHWC predictions in timestamp order")
    p.hourly_index(times)
    official = p.utc_hour(times) % 3 == 0
    _, height, width, channels = predictions.shape
    canonical = pd.Index([f"{stamp}_{row:02d}_{col:02d}"
                          for stamp in times[official]
                          for row in range(height) for col in range(width)])
    ids = template["id"]
    positions = canonical.get_indexer(ids)
    if len(positions) != len(canonical) or (positions < 0).any():
        raise ValueError("Template IDs differ from the complete official-hour grid")
    values = predictions[official].reshape(-1, channels)[positions]
    return ids, values


def export(data, checkpoint, out):
    if out.exists():
        raise FileExistsError(out)
    inputs = {name: audit.inventory(data / name)
              for name in ("test.npz", "sample_submission.csv")}
    bundle_names = ("weights.pt", "processing.npz", "config.json")
    saved_info = {name: audit.inventory(checkpoint / name) for name in bundle_names}
    config = json.loads((checkpoint / "config.json").read_text(encoding="utf-8"))
    torch.set_num_threads(config.get("threads", 4))
    training = None
    if (checkpoint / "training.json").exists():
        training = json.loads((checkpoint / "training.json").read_text(encoding="utf-8"))
        for name, info in saved_info.items():
            if training["bundle"][name] != info:
                raise ValueError(f"Training bundle hash mismatch: {name}")
        original_inputs = {PureWindowsPath(path).name: info for path, info in training["inputs"].items()}
        if any(original_inputs.get(name) != info for name, info in inputs.items()):
            raise ValueError("Test or template differs from the recorded inputs")
    bundle = starter.load_bundle(checkpoint, "cpu")
    test = audit.load_npz(data / "test.npz", "X", "times")
    times = test["times"]
    if len(times) != 792 or int((p.utc_hour(times) % 3 == 0).sum()) != 264:
        raise ValueError("Unexpected test hour count")
    test_prediction = infer(bundle, test["X"], times)
    np.testing.assert_array_equal(test_prediction,
                                  infer(starter.load_bundle(checkpoint, "cpu"), test["X"], times))
    probe_verified = False
    probe_path = checkpoint / "checkpoint-probe.npy"
    if probe_path.exists():
        if training is None or audit.inventory(probe_path) != training["bundle"][probe_path.name]:
            raise ValueError("Training probe hash mismatch")
        if audit.inventory(data / "train.npz") != original_inputs.get("train.npz"):
            raise ValueError("Probe source differs from the recorded training file")
        probe = audit.load_npz(data / "train.npz", "X", "times")
        probe_times = probe["times"][:8]
        if np.any(probe_times >= audit.CUTS["Final"][0]):
            raise ValueError("Probe must use development hours")
        np.testing.assert_array_equal(infer(bundle, probe["X"][:8], probe_times),
                                      np.load(probe_path, allow_pickle=False))
        probe_verified = True
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    ids, values = align(template, test_prediction, times)
    if len(ids) != 646800:
        raise ValueError("Unexpected submission row count")
    rh = values[:, 0]
    below, above = int((rh < 0).sum()), int((rh > 100).sum())
    values[:, 0] = np.clip(rh, 0, 100)
    out.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(out / "raw_predictions.npz", predictions=test_prediction, times=times)
    csv_path = out / "submission.csv"
    frame = pd.DataFrame(values, columns=audit.VARS)
    frame.insert(0, "id", ids)
    frame.to_csv(csv_path, index=False, float_format="%.3f", lineterminator="\n", mode="x")
    written = pd.read_csv(csv_path, dtype={"id": str})
    if tuple(written.columns) != COLUMNS or not written["id"].equals(ids):
        raise ValueError("CSV did not preserve template columns and ID order")
    numeric = written[list(audit.VARS)].to_numpy()
    if not np.isfinite(numeric).all() or not ((numeric[:, 0] >= 0) & (numeric[:, 0] <= 100)).all():
        raise ValueError("Invalid serialized values")
    np.testing.assert_allclose(numeric, values, atol=0.000501, rtol=0)
    if any(audit.inventory(data / name) != info for name, info in inputs.items()):
        raise RuntimeError("An original input changed")
    report = dict(status="GENERATED_PENDING_UPLOAD", kaggle_submission_id=None,
                  leaderboard_score=None, test_hours=len(times), official_hours=264,
                  rows=len(written), columns=COLUMNS, units=UNITS, unique_ids=len(written),
                  serialized_ranges={name: [float(column.min()), float(column.max())]
                                     for name, column in zip(audit.VARS, numeric.T)},
                  template_order_verified=True, finite_verified=True,
                  inference_reload_exact=True, training_probe_exact=probe_verified,
                  rh_clipping=dict(below_zero=below, above_100=above, after=0),
                  csv=audit.inventory(csv_path), raw=audit.inventory(out / "raw_predictions.npz"),
                  inputs=inputs, bundle=saved_info, checkpoint_folder=checkpoint.as_posix(),
                  head=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=starter.ROOT,
                                               text=True).strip(),
                  exporter_sha256=audit.inventory(Path(__file__))["sha256"])
    (out / "submission.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    print(json.dumps(export(args.data, args.checkpoint, args.out), indent=2))
