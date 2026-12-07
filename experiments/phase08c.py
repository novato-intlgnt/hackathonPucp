"""Fit RAL-Net on verified competition data using the common chronological runner."""
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch

from hackathonpucp import pipeline as p
from hackathonpucp.ral import RALNet
from phase08b_session7 import seasonal_fit
from phase08b_session13 import ROOT, main, write


class RegionalSamples:
    def __init__(self, samples, horizons):
        self.samples = samples
        self.terrain = samples.terrain
        hours = p.hourly_index(samples.times)
        requested = hours[:, None] + np.asarray(horizons)
        rows = np.searchsorted(hours, requested).clip(max=len(hours) - 1)
        self.rows = np.where(hours[rows] == requested, rows, -1)
        self.anomalies = ((samples.x - samples.fit.gfs_climate[p.utc_hour(samples.times)])
                          / samples.fit.x_scaling.std)

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        source = self.samples.window.source[index]
        sample = self.samples[index]
        x_native = self.anomalies[np.maximum(source, 0)] * (source >= 0)[:, None, None, None]
        keys = ("timestamp", "terrain", "availability", "age_hours", "time_features", "baseline")
        result = {key: sample[key] for key in keys}
        result["x_native"] = np.moveaxis(x_native, -1, 1)
        if self.samples.y is not None:
            targets, masks = [], []
            for row in self.rows[index]:
                if row < 0:
                    targets.append(np.zeros_like(sample["baseline"]))
                    masks.append(np.zeros_like(sample["baseline"], dtype=bool))
                else:
                    objective = sample if row == index else self.samples[row]
                    targets.append(objective["residual_normalized"])
                    masks.append(objective["supervision"])
            result.update(residual_normalized=np.stack(targets), supervision=np.stack(masks))
        return result


class RegionalTask:
    """Fit and evaluate a regional-local model on the chronological development folds."""

    sources = (Path(__file__).resolve(), ROOT / "src/hackathonpucp/ral.py")

    def __init__(self, variant, config):
        self.settings = config["model"] | {"width": config["width"]} | config["variants"][variant]
        horizons = tuple(self.settings["horizons"])
        if horizons not in ((0,), (-1, 0, 1)):
            raise ValueError("Expected central or three-horizon supervision")
        if (self.settings["formulation"] not in ("A", "B")
                or self.settings["climatology"] not in ("original", "half15")
                or self.settings["linear"] not in ("off", "zero", "interpolation", "anchored")):
            raise ValueError("Invalid baseline or linear initialization")
        self.center = horizons.index(0)

    def fitted(self, fitted, x, y, dates):
        if self.settings["climatology"] == "half15":
            end = dates[-1]
            cutoff = np.datetime_as_string(
                np.datetime64(f"{end[:4]}-{end[4:6]}-{end[6:8]}T{end[8:]}")
                + np.timedelta64(1, "h"), unit="h")
            cutoff = cutoff.replace("-", "").replace("T", "")
            fitted, _ = seasonal_fit(x, y, dates, fitted.grid, cutoff, "half15")
        if self.settings["formulation"] == "B":
            fitted = replace(fitted, baseline_name="climatology")
            scaling = p.Scaling.fit(y - fitted.baseline(x, dates), p.supervision(dates, y, fitted.variant))
            fitted = replace(fitted, residual_scaling=scaling)
        return fitted

    def dataset(self, fitted):
        def build(*args, **kwargs):
            return RegionalSamples(fitted.dataset(*args, **kwargs, lags=self.settings["lags"]),
                                   self.settings["horizons"])
        return build

    def model(self, fitted, terrain_channels):
        return RALNet(fitted.grid, terrain_channels, self.settings,
                      fitted.x_scaling.std, fitted.residual_scaling)

    def loss(self, prediction, batch, scale, weights):
        error = (prediction.float() - batch["residual_normalized"]) * scale
        mask = batch["supervision"] * weights[:, None, None, None, None]
        mass = mask.sum((0, 3, 4))
        rmse = ((error.square() * mask).sum((0, 3, 4)) / mass.clamp_min(1) + 1e-8).sqrt()
        by_horizon = (rmse * (mass > 0)).sum(1) / (mass > 0).sum(1).clamp_min(1)
        horizon_weights = prediction.new_tensor([1 if h == 0 else .25 for h in self.settings["horizons"]])
        return (by_horizon * horizon_weights).sum()

    def save(self, fitted, out):
        write(out / "model_config.json", dict(settings=self.settings, baseline=fitted.baseline_name,
                                              supervision=fitted.variant))
        np.savez_compressed(out / "processing.npz", **fitted.grid,
                            gfs_climate=fitted.gfs_climate, wrf_climate=fitted.wrf_climate,
                            x_mean=fitted.x_scaling.mean, x_std=fitted.x_scaling.std,
                            residual_mean=fitted.residual_scaling.mean, residual_std=fitted.residual_scaling.std)

    @staticmethod
    def plot_curves(selection, refit, selected, out):
        from matplotlib.figure import Figure

        fig = Figure(figsize=(7, 5), layout="constrained")
        axes = fig.subplots(2, 1, sharex=True)
        for label, rows in (("Selección", selection), ("Reajuste", refit)):
            axes[0].plot([row["epoch"] for row in rows], [row["loss"] for row in rows], label=label)
        axes[0].set_ylabel("Pérdida de ajuste")
        axes[0].legend()
        axes[1].plot([row["epoch"] for row in selection], [row["inner_skill"] for row in selection])
        axes[1].axvline(selected, color="0.5", linestyle="--")
        axes[1].set(xlabel="Época", ylabel="Skill interno")
        fig.savefig(out / "curves.png", dpi=150)


def load_bundle(folder, device="cpu", *, task_type=RegionalTask):
    from phase08b_session13 import read

    folder = Path(folder)
    config = read(folder / "model_config.json")
    with np.load(folder / "processing.npz", allow_pickle=False) as archive:
        grid = {name: archive[name] for name in
                ("gfs_lats", "gfs_lons", "wrf_lats", "wrf_lons", "dem", "vars")}
        fitted = p.FittedFold(None, config["supervision"], config["baseline"], grid,
                              archive["gfs_climate"], archive["wrf_climate"],
                              p.Scaling(archive["x_mean"], archive["x_std"]),
                              p.Scaling(archive["residual_mean"], archive["residual_std"]))
    task = task_type("saved", {"width": config["settings"]["width"], "model": config["settings"],
                                  "variants": {"saved": {}}})
    model = task.model(fitted, p.terrain_features(grid, slopes=True).shape[0])
    model.load_state_dict(torch.load(folder / "model.pt", map_location="cpu", weights_only=True))
    model = torch.nn.utils.convert_conv2d_weight_memory_format(model.to(device), torch.channels_last)
    return task, fitted, model.eval()


if __name__ == "__main__":
    main(config_name="phase08c", task_type=RegionalTask)
