"""Run the independent evaluation and its gated follow-up in separate CPU processes."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

from phase08 import ROOT, read


def finish(data, run):
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTHONUTF8="1",
               OMP_NUM_THREADS="4", OPENBLAS_NUM_THREADS="4")

    def python(*args):
        subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, env=env, check=True)

    def phase(action, out, *args):
        python("experiments/phase08.py", action, data, out, *args)

    dev, holdout, full = (run / name for name in ("dev", "holdout", "full"))
    gate = holdout / "evaluation.json"
    python("-m", "unittest", "discover", "-s", "tests")
    phase("evaluate", holdout, "--runs", dev)
    phase("verify", holdout, "--runs", dev)
    for model in ("E00", "E04", "E16"):
        phase("benchmark", run / f"benchmark/{model}.json", "--runs", dev, "--model", model)
    if read(gate)["accepted"]:
        for model in ("E04", "calibrated"):
            phase("train", full / model, "--model", model, "--gate", gate)
        for folder in ("submission", "submission-repeat"):
            phase("export", run / folder, "--runs", full, "--gate", gate)
    python("experiments/phase08_report.py", run)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    finish(args.data.resolve(), args.run.resolve())
