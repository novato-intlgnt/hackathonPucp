"""Run the phase-06 controls sequentially from the repository root."""

import argparse
import os
from pathlib import Path
import subprocess
import sys


QUICK = {
    "E04-control": ("--compare-selection",),
    "E04-calibrated": ("--baseline", "anomaly_calibrated"),
    "E05-weighted": ("--loss", "weighted_mse"),
    "E07-terrain": ("--terrain",),
    "E04-dilated": ("--architecture", "dilated"),
    "E09-unet": ("--architecture", "unet"),
    "E10-cnn": ("--architecture", "temporal_cnn", "--window", "exact"),
    "E10-lstm": ("--architecture", "convlstm", "--window", "exact"),
}
CORE = {name: QUICK[name] for name in ("E04-calibrated", "E07-terrain", "E05-weighted")}
RESEED = {
    "E04-paired-s1": ("--compare-selection",),
    "E00-paired-s1": ("--baseline", "climatology"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("quick", "core", "reseed"))
    parser.add_argument("fold", choices=("F1", "F2", "F3"))
    parser.add_argument("--trial", help="Run one named comparison from the chosen stage")
    parser.add_argument("--runs", type=Path, default=Path(".local-runs"))
    args = parser.parse_args()
    stages = {"quick": (QUICK, 2, 0), "core": (CORE, 25, 0), "reseed": (RESEED, 25, 1)}
    trials, epochs, seed = stages[args.stage]
    if args.trial:
        if args.trial not in trials:
            parser.error(f"Available trials: {', '.join(trials)}")
        trials = {args.trial: trials[args.trial]}
    env = os.environ | {"PYTHONPATH": "src", "OMP_NUM_THREADS": "4", "MKL_NUM_THREADS": "4"}
    root = Path(__file__).resolve().parents[2]
    for name, options in trials.items():
        path = args.runs / f"phase06-{args.stage}-{name}-{args.fold}"
        default = () if "--baseline" in options else ("--baseline", "anomaly")
        subprocess.run([sys.executable, "-m", "hackathonpucp.starter_eval", "data", str(path),
                        args.fold, "--processing", "common", "--epochs", str(epochs),
                        "--seed", str(seed), *default, *options], env=env, cwd=root, check=True)


if __name__ == "__main__":
    main()
