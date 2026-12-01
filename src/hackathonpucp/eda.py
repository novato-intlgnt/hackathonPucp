"""Phase 02 descriptive diagnostics. Outputs are local competition derivatives."""

import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import platform

import numpy as np

from hackathonpucp.data_audit import CUTS, HOUR, STAMP, VARS, inventory, parse_stamp, repeated_frames, time_quality

LAGS = (1, 3, 6, 12, 24)
DEVELOPMENT_END = CUTS["Final"][0]
DAYS = ("20240310", "20240311")
PERCENTILES = (0, 0.1, 1, 5, 25, 50, 75, 95, 99, 99.9, 100)


def hours(times):
    return np.array([f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[8:]}" for s in times],
                    dtype="datetime64[h]").astype("int64")


def temporal(times):
    info = time_quality(times)
    h = hours(times)
    if np.any(np.diff(h) <= 0):
        raise ValueError("Expected strictly increasing hourly timestamps")
    info["gap_duration_histogram"] = dict(Counter(g["missing_hours"] for g in info["gaps"]))
    for gap in info["gaps"]:
        gap["first_missing"] = (parse_stamp(gap["after"]) + HOUR).strftime(STAMP)
        gap["last_missing"] = (parse_stamp(gap["before"]) - HOUR).strftime(STAMP)
    info["windows"] = {}
    for length in LAGS:
        requested = h[:, None] - np.arange(length)
        available = np.isin(requested, h)
        previous = np.searchsorted(h, requested, side="right") - 1
        age = requested - h[np.maximum(previous, 0)]
        missing = ~available
        recoverable = missing & (previous >= 0)
        info["windows"][length] = {
            "complete": int(available.all(axis=1).sum()),
            "incomplete": int(missing.any(axis=1).sum()),
            "observed_slots_histogram": dict(Counter(map(int, available.sum(axis=1)))),
            "starter_current_repeats": int(missing.sum()),
            "asof_previous_age_hours": dict(Counter(map(int, age[recoverable]))),
            "asof_without_history": int((missing & (previous < 0)).sum()),
        }
    return info


def fallback_diagnostics(x, times):
    h = hours(times)
    rows = {}
    for length in LAGS[1:]:
        requested = h[:, None] - np.arange(length)
        previous = np.searchsorted(h, requested, side="right") - 1
        safe = np.maximum(previous, 0)
        mask = (previous >= 0) & (h[safe] != requested)
        anchors, slots = np.where(mask)
        past = safe[anchors, slots]
        delta = x[anchors] - x[past]
        rows[length] = {"slots_with_both_candidates": len(past),
                        "candidate_difference": errors(delta) if len(past) else None}
    # On complete triplets with a fourth observed hour, hide each requested lag.
    control = {}
    for lag in (1, 2):
        anchors = np.flatnonzero(np.isin(h - lag - 1, h) & np.isin(h - lag, h))
        target = np.searchsorted(h, h[anchors] - lag)
        prior = np.searchsorted(h, h[anchors] - lag - 1)
        control[lag] = {"n": len(target), "starter": errors(x[anchors] - x[target]),
                        "previous": errors(x[prior] - x[target])}
    return {"natural_gaps_candidate_difference": rows, "artificial_single_missing_lag": control}


def target_masks(times):
    first = np.char.startswith(times, DAYS[0])
    second = np.char.startswith(times, DAYS[1])
    return {"gfs_valid": np.ones(len(times), dtype=bool), "D0": np.ones(len(times), dtype=bool),
            "D1": ~second, "D2": ~first, "D3": ~(first | second)}


def interpolate(x, grid):
    lat = grid["gfs_lats"][::-1].astype(float)
    lon = grid["gfs_lons"].astype(float)

    def brackets(axis, points):
        if np.any(np.diff(axis) <= 0) or np.any((points < axis[0]) | (points > axis[-1])):
            raise ValueError("Interpolation requires increasing axes and in-domain WRF")
        right = np.searchsorted(axis, points, side="right").clip(1, len(axis) - 1)
        return right - 1, (points - axis[right - 1]) / (axis[right] - axis[right - 1])

    i, a = brackets(lat, grid["wrf_lats"])
    j, b = brackets(lon, grid["wrf_lons"])
    a = a.astype(np.float32)[None, :, None, None]
    b = b.astype(np.float32)[None, None, :, None]
    x = x[:, ::-1]
    return ((1-a) * ((1-b)*x[:, i[:, None], j] + b*x[:, i[:, None], j+1])
            + a * ((1-b)*x[:, i[:, None]+1, j] + b*x[:, i[:, None]+1, j+1]))


def errors(delta):
    axes = tuple(range(delta.ndim - 1))
    return {name: dict(zip(VARS, np.asarray(value).tolist())) for name, value in {
        "bias": delta.mean(axis=axes, dtype=float),
        "mae": np.abs(delta).mean(axis=axes, dtype=float),
        "rms": np.sqrt(np.square(delta).mean(axis=axes, dtype=float)),
    }.items()}


def same_bytes(a, b):
    return a.tobytes() == b.tobytes()


def duplicates(x, y, baseline, times):
    pos = {s: i for i, s in enumerate(times)}
    fields = {"GFS": x, "WRF": y}
    groups = {}
    for source, array in fields.items():
        groups[source] = {}
        for label, values in [("all", array), *zip(VARS, array.transpose(3, 0, 1, 2))]:
            matches = repeated_frames(values, times)
            if any(not same_bytes(values[pos[g[0]]], values[pos[s]])
                   for g in matches for s in g[1:]):
                raise ValueError("Hash collision")
            groups[source][label] = matches
    blocks = []
    for source, source_groups in groups.items():
        for channel, channel_groups in source_groups.items():
            pairs = sorted((a, b) for g in channel_groups for a, b in itertools.combinations(g, 2))
            by_lag = {}
            for a, b in pairs:
                left, right = hours([a, b])
                by_lag.setdefault(int(right-left), []).append((a, b, left))
            for lag, matches in by_lag.items():
                for _, run in itertools.groupby(enumerate(matches), lambda p: p[1][2]-p[0]):
                    sequence = [m for _, m in run]
                    if len(sequence) > 1:
                        blocks.append({"source": source, "channel": channel, "lag_hours": lag,
                                       "first_pair": sequence[0][:2], "last_pair": sequence[-1][:2],
                                       "length": len(sequence)})
    a, b = ([pos[day + f"{h:02}"] for h in range(24)] for day in DAYS)
    comparisons = []
    for i, j in zip(a, b):
        comparisons.append({
            "utc": [str(times[i]), str(times[j])],
            "wrf_exact": same_bytes(y[i], y[j]),
            "wrf_channel_exact": {v: same_bytes(y[i, ..., k], y[j, ..., k])
                                  for k, v in enumerate(VARS)},
            "gfs_exact": same_bytes(x[i], x[j]),
            "gfs_change_11_minus_10": errors(x[j]-x[i]),
            "residual_10": errors(y[i]-baseline[i]),
            "residual_11": errors(y[j]-baseline[j]),
        })
    continuity = []
    series = {"GFS": x, "WRF": y, "residual": y-baseline}
    h = hours(times)
    adjacent = np.flatnonzero(np.diff(h) == 1) + 1
    for i in adjacent[(times[adjacent] >= "2024030900") & (times[adjacent] <= "2024031300")]:
        continuity.append({"utc": str(times[i]), **{
            name: errors(z[i]-z[i-1])["rms"]
            for name, z in series.items()}})
    others = adjacent[(times[adjacent] < "2024031000") | (times[adjacent] > "2024031200")]
    reference = np.sqrt(np.square(y[others]-y[others-1]).mean(axis=(1, 2)))
    reference_hours = np.array([int(s[-2:]) for s in times[others]])
    by_hour = {f"{hour:02}": {"n": int((reference_hours == hour).sum()),
                             "median_rms": np.median(reference[reference_hours == hour], axis=0).tolist()}
               for hour in sorted(set(reference_hours))}
    for row in continuity:
        row["wrf_development_reference_percentile"] = dict(zip(
            VARS, (100*(reference <= list(row["WRF"].values())).mean(axis=0)).tolist()))
        same_hour = reference[reference_hours == int(row["utc"][-2:])]
        row["wrf_same_hour_reference_percentile"] = dict(zip(
            VARS, (100*(same_hour <= list(row["WRF"].values())).mean(axis=0)).tolist()))
    b24 = np.flatnonzero(np.isin(h-24, h) & ~np.char.startswith(times, DAYS[1]))
    a24 = np.searchsorted(h, h[b24]-24)
    references = {}
    for name, z in series.items():
        observed = np.sqrt(np.square(z[b24]-z[a24]).mean(axis=(1, 2)))
        incident = np.sqrt(np.square(z[b]-z[a]).mean(axis=(1, 2)))
        references[name] = {"reference_hours": len(b24),
                            "reference_p05_median_p95": np.percentile(observed, [5, 50, 95], axis=0).tolist(),
                            "duplicate_pair_median": np.median(incident, axis=0).tolist()}
    return {"groups": groups, "blocks": blocks, "hourly_pairs": comparisons,
            "same_hour_24h_reference": references,
            "gfs_day_difference": errors(x[b]-x[a]),
            "residual_day_10": errors(y[a]-baseline[a]), "residual_day_11": errors(y[b]-baseline[b]),
            "residual_day_change": errors((y[b]-baseline[b])-(y[a]-baseline[a])),
            "continuity": continuity, "wrf_transition_reference_by_utc_hour": by_hour}


def distribution(z, times):
    result = {}
    for k, v in enumerate(VARS):
        field = z[..., k]
        flat = field.ravel()
        record = {"n": flat.size, "mean": float(flat.mean(dtype=float)),
                  "sd": float(flat.std(dtype=float)),
                  "percentiles": np.percentile(flat, PERCENTILES).tolist()}
        for label, index in (("min", flat.argmin()), ("max", flat.argmax())):
            t, row, col = np.unravel_index(index, field.shape)
            record[label] = {"value": float(flat[index]), "utc": str(times[t]),
                             "row": int(row), "col": int(col)}
        result[v] = record
    return result


def rh_time_counts(z, times):
    result = {}
    for labels in (np.array([s[-2:] for s in times]), np.array([s[:6] for s in times])):
        result.update({group: rh_counts(z[labels == group]) for group in sorted(set(labels))})
    return result


def rh_zero_context(y, times, dem):
    rh = y[..., 0]
    h = hours(times)
    records = []
    for i, row, col in np.argwhere(rh == 0):
        neighbors = rh[i, max(0, row-1):row+2, max(0, col-1):col+2].ravel()
        center = (row > 0)*min(3, rh.shape[2]-max(0, col-1)) + (col > 0)
        neighbors = np.delete(neighbors, int(center))
        records.append({"utc": str(times[i]), "row": int(row), "col": int(col),
                        "elevation_m": float(dem[row, col]),
                        "neighbors_min_max": [float(neighbors.min()), float(neighbors.max())],
                        "adjacent_hours": {str(times[j]): float(rh[j, row, col])
                                           for j in (i-1, i+1) if 0 <= j < len(h) and abs(h[j]-h[i]) == 1}})
    return records


def rh_counts(z):
    rh = z[..., 0]
    return {"n": rh.size, "zero": int((rh == 0).sum()), "hundred": int((rh == 100).sum()),
            "below_zero": int((rh < 0).sum()), "above_hundred": int((rh > 100).sum())}


def wind(z):
    u, v = z[..., 2], z[..., 3]
    speed = np.hypot(u, v)
    direction = np.degrees(np.arctan2(-u, -v)) % 360
    sector = np.floor((direction + 22.5) / 45).astype(int) % 8
    return {"speed_percentiles": np.percentile(speed, PERCENTILES).tolist(),
            "uv_correlation": float(np.corrcoef(u.ravel(), v.ravel())[0, 1]),
            "calm_below_0_5_m_s": int((speed < .5).sum()),
            "from_N_NE_E_SE_S_SW_W_NW": np.bincount(sector[speed >= .5], minlength=8).tolist()}


def autocorrelation(z, times):
    h = hours(times)
    # Remove the development mean per cell to avoid spatial climatology dominating persistence.
    anomaly = z - z.mean(axis=0, dtype=float).astype(np.float32)
    result = {}
    for lag in (1, 2, 3, 6, 12, 24, 48, 72):
        b = np.flatnonzero(np.isin(h-lag, h))
        a = np.searchsorted(h, h[b]-lag)
        left, right = anomaly[a], anomaly[b]
        axes = (0, 1, 2)
        left -= left.mean(axis=axes, dtype=float).astype(np.float32)
        right -= right.mean(axis=axes, dtype=float).astype(np.float32)
        norm = np.sqrt(np.square(left).sum(axis=axes, dtype=float)
                       * np.square(right).sum(axis=axes, dtype=float))
        result[lag] = {"hour_pairs": len(b), "r": dict(zip(
            VARS, ((left*right).sum(axis=axes, dtype=float)/norm).tolist()))}
    return result


def correlation(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def physical(y, residual, times, grid):
    dem = grid["dem"].astype(float) / 1000
    lat, lon = grid["wrf_lats"], grid["wrf_lons"]
    north, east = np.gradient(dem, lat.astype(float)*111.2, lon.astype(float)*111.2)
    east /= np.cos(np.radians(lat[:, None]))
    slope = np.hypot(east, north)
    speed = np.hypot(y[..., 2], y[..., 3])
    temp, rh = y[..., 1], y[..., 0]
    celsius = temp - 273.15
    vapor = rh / 100 * 6.112 * np.exp(17.67*celsius/(celsius+243.5))
    result = {"thermal_gradients": {}, "time_groups": {}, "elevation": {},
              "terrain": {"mean_speed_vs_elevation": correlation(speed.mean(axis=0), dem),
                          "mean_speed_vs_slope": correlation(speed.mean(axis=0), slope),
                          "mean_u_vs_east_slope": correlation(y[..., 2].mean(axis=0), east),
                          "mean_v_vs_north_slope": correlation(y[..., 3].mean(axis=0), north)}}
    for label, mask in {"all": dem > -np.inf, "0–2 km": dem < 2,
                         "2–4 km": (dem >= 2) & (dem < 4), "4+ km": dem >= 4}.items():
        elev = dem[mask] - dem[mask].mean()
        # Remove linear latitude/longitude trends as a sensitivity check.
        yy, xx = np.meshgrid(lat, lon, indexing="ij")
        coords = np.column_stack([np.ones(mask.sum()), yy[mask], xx[mask]])
        detrended = elev - coords @ np.linalg.lstsq(coords, elev, rcond=None)[0]
        slope_t = temp[:, mask] @ elev / (elev @ elev)
        slope_partial = temp[:, mask] @ detrended / (detrended @ detrended)
        slope_res = residual[..., 1][:, mask] @ elev / (elev @ elev)
        hour = np.array([int(s[-2:]) for s in times])
        median_rh = np.median(rh.mean(axis=(1, 2)))
        median_speed = np.median(speed.mean(axis=(1, 2)))
        thermal = {"all": np.ones(len(times), bool),
                   "humid_half": rh.mean(axis=(1, 2)) >= median_rh,
                   "dry_half": rh.mean(axis=(1, 2)) < median_rh,
                   "windy_half": speed.mean(axis=(1, 2)) >= median_speed,
                   "calm_half": speed.mean(axis=(1, 2)) < median_speed}
        thermal.update({f"utc_{h:02}": hour == h for h in range(24)})
        thermal.update({f"month_{m}": np.char.startswith(times, m) for m in sorted(set(s[:6] for s in times))})
        result["thermal_gradients"][label] = {g: {
            "hours": int(t.sum()),
            "T_K_per_km_p05_median_p95": np.percentile(slope_t[t], [5, 50, 95]).tolist(),
            "T_partial_K_per_km_p05_median_p95": np.percentile(slope_partial[t], [5, 50, 95]).tolist(),
            "positive_T_hours": int((slope_t[t] > 0).sum()),
            "residual_T_K_per_km_p05_median_p95": np.percentile(slope_res[t], [5, 50, 95]).tolist(),
        } for g, t in thermal.items()}
        result["elevation"][label] = {
            "cells": int(mask.sum()),
            "wrf_mean": y[:, mask].mean(axis=(0, 1), dtype=float).tolist(),
            "wrf_p05_median_p95": np.percentile(y[:, mask], [5, 50, 95], axis=(0, 1)).tolist(),
            "rh": rh_counts(y[:, mask]), "wind": wind(y[:, mask]),
            "residual": errors(residual[:, mask]),
            "mean_utc_cellwise_T_RH_r": float(np.mean([
                correlation(a[mask], b[mask]) for a, b in zip(temp, rh)])),
            "mean_utc_cellwise_T_vapor_r": float(np.mean([
                correlation(a[mask], b[mask]) for a, b in zip(temp, vapor)])),
        }
    result["regime_thresholds"] = {"domain_mean_RH": float(median_rh),
                                   "domain_mean_speed_m_s": float(median_speed)}
    for prefix, labels in (("utc", [s[-2:] for s in times]), ("month", [s[:6] for s in times])):
        labels = np.array(labels)
        for group in sorted(set(labels)):
            mask = labels == group
            r = residual[mask]
            yy = y[mask]
            base = yy - r
            result["time_groups"][f"{prefix}_{group}"] = {
                "hours": int(mask.sum()), "WRF_mean": yy.mean(axis=(0, 1, 2), dtype=float).tolist(),
                "GFS_interp_mean": base.mean(axis=(0, 1, 2), dtype=float).tolist(),
                "WRF_hourly_domain_mean_sd": yy.mean(axis=(1, 2)).std(axis=0).tolist(),
                "rh": rh_counts(yy), "wind": wind(yy), "residual": errors(r),
            }
    return result


def figures(out, x, y, residual, times, grid, report):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pairs = report["duplicate"]["continuity"]
    fig, ax = plt.subplots(4, 1, figsize=(11, 8), sharex=True, layout="constrained")
    for k, v in enumerate(VARS):
        for source in ("GFS", "WRF", "residual"):
            ax[k].plot([r[source][v] for r in pairs], label=source)
        ax[k].set_ylabel(f"RMS Δ {v}")
        for i, row in enumerate(pairs):
            if row["utc"].endswith("00"):
                ax[k].axvline(i, color="0.7", linewidth=.7)
    ticks = [(i, r["utc"]) for i, r in enumerate(pairs) if r["utc"].endswith("00")]
    ax[-1].set_xticks([i for i, _ in ticks], [s[4:8] for _, s in ticks])
    ax[-1].set_xlabel("Hora UTC · marzo 2024")
    ax[0].legend(ncol=3)
    fig.savefig(out / "duplicacion.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(2, 4, figsize=(13, 6), layout="constrained")
    daily = report["physical"]["time_groups"]
    for k, v in enumerate(VARS):
        bins = np.linspace(min(x[..., k].min(), y[..., k].min()),
                           max(x[..., k].max(), y[..., k].max()), 65)
        for name, z in (("GFS nativo", x), ("WRF", y)):
            ax[0, k].hist(z[..., k].ravel(), bins=bins, density=True, histtype="step", label=name)
        for name, field in (("GFS interpolado", "GFS_interp_mean"), ("WRF", "WRF_mean")):
            ax[1, k].plot(range(24), [daily[f"utc_{h:02}"][field][k] for h in range(24)], label=name)
        ax[0, k].set_title(v)
        ax[1, k].set_xlabel("Hora UTC")
    ax[0, 0].set_ylabel("Densidad")
    ax[0, 0].legend()
    ax[1, 0].legend()
    fig.savefig(out / "distribuciones.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(3, 4, figsize=(13, 10), layout="constrained")
    for row, (name, z) in enumerate((("GFS interpolado", y-residual), ("WRF", y), ("WRF − GFS", residual))):
        for k, v in enumerate(VARS):
            mesh = ax[row, k].pcolormesh(grid["wrf_lons"], grid["wrf_lats"], z[..., k].mean(axis=0),
                                         shading="auto", cmap="RdBu_r" if row == 2 else "viridis")
            ax[row, k].set_title(f"{name} · {v}")
            ax[row, k].set_aspect("equal")
            fig.colorbar(mesh, ax=ax[row, k], shrink=.75)
    fig.supxlabel("Longitud (°)")
    fig.supylabel("Latitud (°)")
    fig.savefig(out / "mapas.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    for band, rows in report["physical"]["thermal_gradients"].items():
        p = np.array([rows[f"utc_{h:02}"]["T_K_per_km_p05_median_p95"] for h in range(24)])
        line, = ax[0].plot(range(24), p[:, 1], label=band)
        ax[0].fill_between(range(24), p[:, 0], p[:, 2], color=line.get_color(), alpha=.10)
    ax[0].set(xlabel="Hora UTC", ylabel="Pendiente efectiva T (K/km)")
    ax[0].legend()
    elev = grid["dem"].ravel()
    ax[1].hexbin(elev, residual[..., 1].mean(axis=0).ravel(), gridsize=36, mincnt=1)
    ax[1].set(xlabel="DEM (m)", ylabel="Residuo térmico medio (K)")
    fig.savefig(out / "gradientes.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    compass = ("N", "NE", "E", "SE", "S", "SO", "O", "NO")
    for name in ("GFS", "WRF"):
        counts = np.array(report["distributions"][name]["wind"]["from_N_NE_E_SE_S_SW_W_NW"])
        ax[0].plot(compass, 100*counts/counts.sum(), marker="o", label=name)
    ax[0].set(ylabel="% de casos con velocidad ≥ 0.5 m/s", xlabel="Dirección de procedencia")
    ax[0].legend()
    for axis, value in zip(ax[1:], (0, 100)):
        rate = 100*(y[..., 0] == value).mean(axis=0)
        mesh = axis.pcolormesh(grid["wrf_lons"], grid["wrf_lats"], rate, shading="auto")
        axis.set(title=f"WRF · RH = {value}%", xlabel="Longitud (°)", ylabel="Latitud (°)", aspect="equal")
        fig.colorbar(mesh, ax=axis, label="% de horas")
    fig.savefig(out / "humedad_viento.png", dpi=150)
    plt.close(fig)


def run(data, out):
    paths = [data / name for name in ("train.npz", "test.npz", "static.npz", "sample_submission.csv")]
    before = {p.name: inventory(p) for p in paths}
    with np.load(paths[0], allow_pickle=False) as train, np.load(paths[1], allow_pickle=False) as test:
        train_times = train["times"]
        temporal_report = {"train": temporal(train_times), "test": temporal(test["times"])}
        dev = train_times < DEVELOPMENT_END
        times = train_times[dev]
        x, y = train["X"][dev], train["Y"][dev]
    with np.load(paths[2], allow_pickle=False) as static:
        grid = dict(static)
    if (tuple(grid["vars"]) != VARS or x.shape[1:] != (17, 13, 4)
            or y.shape[1:] != (70, 35, 4) or grid["dem"].shape != y.shape[1:3]
            or not all(np.isfinite(z).all() for z in (x, y, grid["dem"]))):
        raise ValueError("Development data diverge from the audited contract")
    baseline = interpolate(x, grid)
    residual = y - baseline
    masks = target_masks(times)
    temporal_report["development"] = temporal(times)
    temporal_report["fallback_development"] = fallback_diagnostics(x, times)
    report = {"provenance": {"inputs": before, "python": platform.python_version(),
                              "numpy": np.__version__, "source": inventory(Path(__file__)),
                              "development_first": str(times[0]), "development_last": str(times[-1]),
                              "development_hours": len(times), "variable_order": VARS,
                              "percentile_levels": PERCENTILES},
              "temporal": temporal_report,
              "duplicate": duplicates(x, y, baseline, times),
              "mask_counts": {k: int(v.sum()) for k, v in masks.items()},
              "wrf_rh_zero_context": rh_zero_context(y, times, grid["dem"]),
              "distributions": {}, "physical": physical(y, residual, times, grid),
              "residual": errors(residual), "folds": {}}
    for name, z in {"GFS": x, "WRF": y, "GFS_interp": baseline}.items():
        report["distributions"][name] = {"variables": distribution(z, times), "rh": rh_counts(z),
                                         "rh_by_utc_hour_and_month": rh_time_counts(z, times),
                                         "wind": wind(z), "autocorrelation": autocorrelation(z, times)}
    report["mask_descriptive_sensitivity"] = {
        k: {"hours": int(mask.sum()), "rh_counts": rh_counts(y[mask]),
            "interpolation_residual": errors(residual[mask])}
        for k, mask in masks.items() if k != "gfs_valid"
    }
    for fold, (start, end) in tuple(CUTS.items())[:-1]:
        select = (times >= start) & (times < end)
        report["folds"][fold] = {"hours": int(select.sum()), "WRF_RH": rh_counts(y[select]),
                                 "GFS_RH": rh_counts(x[select]), "residual": errors(residual[select])}
    out.mkdir(parents=True, exist_ok=False)
    figures(out, x, y, residual, times, grid, report)
    np.savez_compressed(out / "target_masks_development.npz", times=times, **masks)
    np.savez_compressed(out / "spatial_development.npz", dem=grid["dem"], wrf_lats=grid["wrf_lats"],
                        wrf_lons=grid["wrf_lons"], gfs_lats=grid["gfs_lats"], gfs_lons=grid["gfs_lons"],
                        gfs_mean=x.mean(axis=0), gfs_sd=x.std(axis=0), wrf_mean=y.mean(axis=0),
                        wrf_sd=y.std(axis=0), residual_mean=residual.mean(axis=0),
                        residual_rms=np.sqrt(np.square(residual).mean(axis=0)),
                        **{f"{name}_RH_{value}_count": (z[..., 0] == value).sum(axis=0)
                           for name, z in (("GFS", x), ("WRF", y)) for value in (0, 100)})
    if before != {p.name: inventory(p) for p in paths}:
        raise RuntimeError("Input hashes changed during EDA")
    (out / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.data, args.out)
