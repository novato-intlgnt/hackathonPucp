"""Timestamp-aligned, fold-local preprocessing for the common data pipeline."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from hackathonpucp.data_audit import CUTS, VARS, load_npz, parse_stamp
from hackathonpucp.eda import hours, interpolate, target_masks

BASELINES = ("climatology", "interpolation", "anomaly")
REF = np.array([25.360, 2.0652, 2.6776, 2.0876])


def hourly_index(times):
    for stamp in times:
        parse_stamp(stamp)
    index = hours(times)
    if not len(index) or np.any(np.diff(index) <= 0):
        raise ValueError("Expected nonempty, strictly increasing UTC timestamps")
    return index


def fold_masks(times, fold):
    start, end = CUTS[fold]
    return times < start, (times >= start) & (times < end)


@dataclass(frozen=True)
class Windows:
    source: np.ndarray
    availability: np.ndarray
    age_hours: np.ndarray

    def values(self, x):
        # Missing slots are neutral in the representation passed by the caller.
        return np.where((self.source >= 0)[..., None, None, None],
                        x[np.maximum(self.source, 0)], 0)


def windows(times, length=3, *, policy="previous", max_age=1, lags=None):
    """Signed age is requested time minus source time. Absent slots have NaN age."""
    if length < 1 or max_age < 0 or policy not in ("starter", "previous", "exact"):
        raise ValueError("Invalid window configuration")
    index = hourly_index(times)
    offsets = np.arange(1 - length, 1) if lags is None else np.asarray(lags)
    if (offsets.ndim != 1 or not len(offsets) or offsets.dtype.kind != "i"
            or offsets[-1] != 0 or np.any(np.diff(offsets) <= 0)):
        raise ValueError("Expected increasing integer causal lags ending at zero")
    requested = index[:, None] + offsets
    previous = np.searchsorted(index, requested, side="right") - 1
    age = requested - index[np.maximum(previous, 0)]
    exact = (previous >= 0) & (age == 0)
    if policy == "starter":
        source = np.where(exact, previous, np.arange(len(index))[:, None])
    elif policy == "previous":
        source = np.where((previous >= 0) & (age <= max_age), previous, -1)
    else:
        source = np.where(exact, previous, -1)
    return Windows(source, exact, np.where(source >= 0, requested - index[np.maximum(source, 0)], np.nan))


def check_grid(grid):
    if tuple(grid["vars"]) != VARS:
        raise ValueError("Expected RH, T, U, V")
    for key, direction in (("gfs_lats", -1), ("gfs_lons", 1), ("wrf_lats", 1), ("wrf_lons", 1)):
        axis = grid[key]
        if (axis.ndim != 1 or len(axis) < 2 or not np.isfinite(axis).all()
                or not np.all(direction * np.diff(axis) > 0)):
            raise ValueError(f"Invalid orientation or coordinates: {key}")
    dem = grid["dem"]
    if dem.shape != (len(grid["wrf_lats"]), len(grid["wrf_lons"])) or not np.isfinite(dem).all():
        raise ValueError("DEM must match the finite WRF grid")


def terrain_features(grid, *, slopes=False):
    """Return shared CHW terrain. Optional slopes use local east/north distances."""
    dem = grid["dem"]
    if not slopes:
        return dem[None].astype(np.float32, copy=False)
    lat, lon = (np.deg2rad(grid[f"wrf_{axis}"].astype(float)) for axis in ("lats", "lons"))
    radius = 6_371_000
    dx = np.gradient(dem, lon * radius, axis=1) / np.cos(lat[:, None])
    dy = np.gradient(dem, lat * radius, axis=0)
    return np.stack((dem, dx, dy, np.hypot(dx, dy))).astype(np.float32)


def supervision(times, y, variant):
    if variant not in ("D0", "D1", "D2", "D3"):
        raise ValueError(f"Unknown supervision variant: {variant}")
    return target_masks(times)[variant][:, None, None, None] & np.isfinite(y)


def climatology(values, hour, valid=None):
    fields = []
    for h in range(24):
        selected = hour == h
        z = values[selected]
        if valid is None:
            if not len(z):
                raise ValueError(f"No fit GFS for UTC hour {h}")
            mean = z.mean(axis=0, dtype=np.float64)
        else:
            mask = valid[selected]
            count = mask.sum(axis=0)
            if not count.all():
                raise ValueError(f"No supervised fit value for a WRF cell/channel at UTC hour {h}")
            mean = np.where(mask, z, 0).sum(axis=0, dtype=np.float64) / count
        fields.append(mean)
    return np.asarray(fields, dtype=np.float32)


@dataclass(frozen=True)
class Scaling:
    mean: np.ndarray
    std: np.ndarray

    @classmethod
    def fit(cls, values, valid=None):
        axes = (0, 1, 2)
        if valid is not None:
            values = np.where(valid, values, np.nan)
        mean = np.nanmean(values, axis=axes, dtype=np.float64)
        std = np.nanstd(values, axis=axes, dtype=np.float64)
        return cls(mean.astype(np.float32), np.where(std > 0, std, 1).astype(np.float32))

    def normalize(self, values):
        return (values - self.mean) / self.std

    def restore(self, values):
        return values * self.std + self.mean


def check_fields(x, times, grid, y=None):
    if x.shape != (len(times), len(grid["gfs_lats"]), len(grid["gfs_lons"]), len(VARS)):
        raise ValueError("X must be aligned NHWC on the GFS grid")
    if not np.isfinite(x).all():
        raise ValueError("Expected finite GFS")
    if y is not None and y.shape != (len(times), *grid["dem"].shape, len(VARS)):
        raise ValueError("Y must be aligned NHWC on the WRF grid")


def utc_hour(times):
    return np.array([int(stamp[-2:]) for stamp in times])


@dataclass(frozen=True)
class FittedFold:
    fold: str | None
    variant: str
    baseline_name: str
    grid: dict
    gfs_climate: np.ndarray
    wrf_climate: np.ndarray
    x_scaling: Scaling
    residual_scaling: Scaling
    anomaly_weights: np.ndarray | None = None

    @classmethod
    def fit(cls, x, y, times, grid, fold, variant="D0", baseline="anomaly"):
        if baseline not in (*BASELINES, "anomaly_calibrated"):
            raise ValueError(f"Unknown baseline: {baseline}")
        hourly_index(times)
        check_grid(grid)
        if fold is not None:
            select, _ = fold_masks(times, fold)
            # Slice at the boundary before reading values into fit calculations.
            x, y, times = x[select], y[select], times[select]
        check_fields(x, times, grid, y)
        hour = utc_hour(times)
        valid = supervision(times, y, variant)
        cx = climatology(x, hour)
        cy = climatology(y, hour, valid)
        alpha = None
        if baseline == "anomaly_calibrated":
            anomaly = interpolate(x - cx[hour], grid).astype(np.float64)
            axes = (0, 1, 2)
            numerator = (anomaly * np.where(valid, y - cy[hour], 0)).sum(axes)
            denominator = np.square(np.where(valid, anomaly, 0)).sum(axes)
            alpha = np.divide(numerator, denominator, out=np.zeros(4),
                              where=denominator > 0).astype(np.float32)
        base = baseline_fields(x, hour, grid, cx, cy, baseline, alpha)
        return cls(fold, variant, baseline, grid, cx, cy, Scaling.fit(x),
                   Scaling.fit(y - base, valid), alpha)

    def baseline(self, x, times, name=None):
        return baseline_fields(x, utc_hour(times), self.grid, self.gfs_climate,
                               self.wrf_climate, name or self.baseline_name, self.anomaly_weights)

    def dataset(self, x, times, y=None, *, length=3, policy="previous", max_age=1, slopes=False, lags=None):
        """Use one source partition per call. Prior GFS in that partition may supply context."""
        check_fields(x, times, self.grid, y)
        return Samples(self, x, times, y, windows(times, length, policy=policy, max_age=max_age, lags=lags),
                       terrain_features(self.grid, slopes=slopes))


def baseline_fields(x, hour, grid, cx, cy, name, anomaly_weights=None):
    if name == "climatology":
        return cy[hour]
    if name == "interpolation":
        return interpolate(x, grid)
    if name == "anomaly":
        return cy[hour] + interpolate(x - cx[hour], grid)
    if name == "anomaly_calibrated" and anomaly_weights is not None:
        return cy[hour] + interpolate(x - cx[hour], grid) * anomaly_weights
    raise ValueError(f"Unknown baseline: {name}")


@dataclass
class Samples:
    fit: FittedFold
    x: np.ndarray
    times: np.ndarray
    y: np.ndarray | None
    window: Windows
    terrain: np.ndarray

    def __len__(self):
        return len(self.times)

    def __getitem__(self, index):
        timestamp = self.times[index]
        source = self.window.source[index]
        lag = Windows(source, self.window.availability[index], self.window.age_hours[index])
        raw = self.x[np.maximum(source, 0)]
        present = source >= 0
        normalized = np.where(present[:, None, None, None], self.fit.x_scaling.normalize(raw), 0)
        interpolated = interpolate(lag.values(self.x), self.fit.grid)
        h = int(timestamp[-2:])
        angle = 2 * np.pi * h / 24
        base = self.fit.baseline(self.x[index][None], [timestamp])[0]
        result = {
            "timestamp": str(timestamp),
            "x_native": np.moveaxis(normalized, -1, 1),
            "x_interp": np.moveaxis(interpolated, -1, 1),
            "terrain": self.terrain,
            "time_features": np.array([np.sin(angle), np.cos(angle)], dtype=np.float32),
            "availability": lag.availability,
            "age_hours": lag.age_hours,
            "source_present": present,
            "baseline": np.moveaxis(base, -1, 0),
        }
        if self.y is not None:
            target = self.y[index]
            valid = supervision(np.asarray([timestamp]), target[None], self.fit.variant)[0]
            result["target"] = np.moveaxis(target, -1, 0)
            result["supervision"] = np.moveaxis(valid, -1, 0)
            residual = self.fit.residual_scaling.normalize(target - base)
            result["residual_normalized"] = np.moveaxis(np.where(valid, residual, 0), -1, 0)
        return result


def metrics(prediction, target, times, *, official_hours=True, valid=None, local_reference=None):
    """Global pixel/time metrics in NHWC. An explicit mask changes scoring coverage."""
    if (prediction.shape != target.shape or target.ndim != 4
            or target.shape[0] != len(times) or target.shape[-1] != len(VARS)):
        raise ValueError("Expected matching NHWC fields and timestamps")
    if valid is not None and (valid.shape != target.shape or valid.dtype != bool):
        raise ValueError("Expected a boolean mask matching target")
    select = utc_hour(times) % 3 == 0 if official_hours else slice(None)
    pred = prediction[select]
    delta = pred.astype(np.float64) - target[select]
    mask = np.ones(delta.shape, dtype=bool) if valid is None else valid[select]
    axes = (0, 1, 2)
    counts = mask.sum(axis=axes)
    if not counts.all() or not np.isfinite(delta[mask]).all():
        raise ValueError("Evaluation needs finite scored pairs in every channel")
    delta = np.where(mask, delta, 0)
    rmse = np.sqrt(np.square(delta).sum(axis=axes) / counts)
    result = {"skill": float(1 - (rmse / REF).mean()), "rmse": rmse.tolist(),
              "mae": (np.abs(delta).sum(axis=axes) / counts).tolist(),
              "bias": (delta.sum(axis=axes) / counts).tolist(),
              "count": counts.tolist(),
              "rh_outside": int((((pred[..., 0] < 0) | (pred[..., 0] > 100)) & mask[..., 0]).sum())}
    if local_reference is not None:
        reference = np.asarray(local_reference)
        if reference.shape != REF.shape or not np.isfinite(reference).all() or np.any(reference <= 0):
            raise ValueError("Local RMSE reference must be finite and positive for each variable")
        result["local_skill"] = float(1 - (rmse / reference).mean())
    return result


def load_training(data):
    data = Path(data)
    train = load_npz(data / "train.npz", "X", "Y", "times")
    return train["X"], train["Y"], train["times"], load_npz(data / "static.npz")
