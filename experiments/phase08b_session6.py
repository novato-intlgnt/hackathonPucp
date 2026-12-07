"""Low-cost development pilots using only the official chronological prefixes."""

from time import perf_counter

import numpy as np

from phase08b import p, peak_ram


def weighted_climate(values, hours, weights):
    return np.stack([np.average(values[hours == hour], axis=0, weights=weights[hours == hour])
                     for hour in range(24)]).astype(np.float32)


def climate_pilot(x, y, dates, grid, fit, evaluation, cutoff, record):
    train_x, train_y, train_dates = x[fit], y[fit], dates[fit]
    hours = p.utc_hour(train_dates)
    target_hours = p.utc_hour(dates[evaluation])
    ref = p.FittedFold.fit(train_x, train_y, train_dates, grid, None)
    original = ref.baseline(x[evaluation], dates[evaluation])
    record("Climate-original", original)
    age = (p.hourly_index(np.concatenate((train_dates, [cutoff])))[-1] - p.hourly_index(train_dates)) / 24
    designs = {f"days{days}": (age <= days).astype(float) for days in (30, 60)}
    designs.update({f"half{days}": np.exp2(-age / days) for days in (15, 30, 60)})
    results = {}
    np.testing.assert_allclose(weighted_climate(train_x, hours, np.ones(len(hours))),
                               ref.gfs_climate, rtol=1e-6, atol=1e-6)
    for name, weights in designs.items():
        started = perf_counter()
        assert np.all(np.bincount(hours, weights=weights, minlength=24) > 0)
        keep = weights > 0
        cx = weighted_climate(train_x[keep], hours[keep], weights[keep])
        cy = weighted_climate(train_y[keep], hours[keep], weights[keep])
        residual = train_y[keep] - p.baseline_fields(train_x[keep], hours[keep], grid, cx, cy, "anomaly")
        mean = np.average(residual.mean(axis=(1, 2), dtype=np.float64), axis=0, weights=weights[keep])
        var = np.average(np.square(residual - mean).mean(axis=(1, 2)), axis=0, weights=weights[keep])
        field = p.baseline_fields(x[evaluation], target_hours, grid, cx, cy, "anomaly")
        record(f"Climate-{name}", field, "Climate-original", original)
        results[name] = dict(fit_hours=int(keep.sum()), effective_hours=float(weights.sum()**2 / (weights @ weights)),
                             residual_mean=mean.tolist(), residual_std=np.sqrt(var).tolist(),
                             seconds=perf_counter() - started)
    return results


def relative_elevation(dem, radius):
    padded = np.pad(dem, radius, mode="edge")
    windows = np.lib.stride_tricks.sliding_window_view(padded, (2 * radius + 1,) * 2)
    return (dem - windows.mean(axis=(-2, -1))).astype(np.float32)


def boost_pilot(x, y, dates, grid, fit, evaluation, b, record):
    import lightgbm as lgb

    started = perf_counter()
    fitted = p.FittedFold.fit(x[fit], y[fit], dates[fit], grid, None)
    hours = p.utc_hour(dates)
    base = fitted.baseline(x, dates)
    window = p.windows(dates, 3, policy="exact")
    terrain = np.moveaxis(p.terrain_features(grid, slopes=True), 0, -1)
    dem = terrain[..., 0]
    terrain = np.dstack((terrain, relative_elevation(dem, 2), relative_elevation(dem, 5)))
    cells = dem.size
    flat_y = y.reshape(len(x), cells, 4)
    flat_base = base.reshape(len(x), cells, 4)
    rng = np.random.default_rng(0)

    def row_features(row, columns):
        current = p.interpolate(x[row:row + 1], grid)[0]
        regional = np.array([x[row, sy, sx].mean(axis=(0, 1))
                             for sy in (slice(None, 8), slice(8, None))
                             for sx in (slice(None, 6), slice(6, None))]).ravel()
        lags = [p.interpolate(x[source:source + 1], grid)[0] if source >= 0 else np.zeros_like(current)
                for source in window.source[row, :-1]]
        gradient = np.gradient(current, axis=(0, 1))
        utc = 2 * np.pi * hours[row] / 24
        local = np.concatenate((current, fitted.wrf_climate[hours[row]],
                                base[row] - fitted.wrf_climate[hours[row]],
                                *lags, *gradient, terrain), axis=-1).reshape(cells, -1)
        global_features = np.r_[regional, window.availability[row, :-1], np.sin(utc), np.cos(utc)]
        return np.column_stack((local[columns], np.broadcast_to(global_features, (len(columns), len(global_features))))).astype(np.float32)

    samples = []
    targets = []
    for row in np.flatnonzero(fit):
        columns = rng.choice(cells, min(96, cells), replace=False)
        samples.append(row_features(row, columns))
        targets.append(flat_y[row, columns] - flat_base[row, columns])
    samples, targets = np.concatenate(samples), np.concatenate(targets)
    params = dict(objective="regression", learning_rate=.05, num_leaves=31,
                  min_data_in_leaf=128, deterministic=True, force_col_wise=True,
                  seed=0, num_threads=2, verbosity=-1)
    channels = (0, 2, 3)
    models = [lgb.train(params, lgb.Dataset(samples, label=np.ascontiguousarray(targets[:, channel])), num_boost_round=200)
              for channel in channels]
    field = base[evaluation].copy()
    columns = np.arange(cells)
    for destination, row in enumerate(np.flatnonzero(evaluation)):
        inputs = row_features(row, columns)
        for channel, model in zip(channels, models):
            field[destination, ..., channel] += model.predict(inputs, num_threads=2).reshape(dem.shape)
    record("Boost-RHUV+anomalyT", field)
    if b is not None:
        for weight in (.25, .5, 1.):
            mixed = b.copy()
            mixed[..., list(channels)] = (1 - weight) * b[..., list(channels)] + weight * field[..., list(channels)]
            record(f"Boost-B-{weight:g}", mixed, "B", b)
        for channel, name in zip(channels, ("RH", "U", "V")):
            mixed = b.copy()
            mixed[..., channel] = field[..., channel]
            record(f"Boost-B-{name}", mixed, "B", b)
    return dict(version=lgb.__version__, sample_rows=len(samples), feature_count=samples.shape[1],
                params=params, rounds=200, seconds=perf_counter() - started, peak_ram_bytes=peak_ram())


def evaluate_pilots(pilots, x, y, dates, grid, start, outer, official, b, record):
    fit = dates < start
    evaluation = outer.copy()
    evaluation[outer] = official
    results = {}
    if "climate" in pilots:
        results["climate"] = climate_pilot(x, y, dates, grid, fit, evaluation, start, record)
    if "boost" in pilots:
        results["boost"] = boost_pilot(x, y, dates, grid, fit, evaluation, b, record)
    return results



def wind_projections(east, north, u, v):
    speed = np.hypot(u, v)
    along = np.divide(u, speed, out=np.zeros_like(speed), where=speed >= .5)
    across = np.divide(v, speed, out=np.zeros_like(speed), where=speed >= .5)
    return east * along + north * across, -east * across + north * along



TERRAIN_DESIGNS = {"Topo-relative": 2, "Topo-slopes": 4, "Topo-direction": 6}


def terrain_matrix(x, grid):
    dem, east, north, _ = p.terrain_features(grid, slopes=True)
    static = np.stack([*(relative_elevation(dem, radius) for radius in (2, 5)), east, north], axis=-1)
    wind = p.interpolate(x, grid)
    slopes = wind_projections(east, north, wind[..., 2], wind[..., 3])
    return np.concatenate((np.broadcast_to(static, (*wind.shape[:-1], 4)),
                           np.stack(slopes, axis=-1)), axis=-1).reshape(-1, 6).astype(np.float64)


def topography_pilot(x, grid, truth, w01, w02, history, fold, record):
    started = perf_counter()
    inputs = terrain_matrix(x, grid)
    # The response comes from previously verified exterior W01 forecasts.
    fitted = {}
    if history:
        gram = np.mean([item[0] for item in history.values()], axis=0)
        cross = np.mean([item[1] for item in history.values()], axis=0)
        scale = np.maximum(np.sqrt(gram.diagonal()), 1e-8)
        normalized = gram / np.outer(scale, scale)
        record("Topo-DEM-W01", w01)
        if w02 is not None:
            record("Topo-reference-W02", w02, "Topo-DEM-W01", w01)
        previous_name, previous = "Topo-DEM-W01", w01
        for name, n in TERRAIN_DESIGNS.items():
            weights = np.linalg.solve(normalized[:n, :n] + .1 * np.eye(n),
                                      cross[:n] / scale[:n, None]) / scale[:n, None]
            field = w01.copy()
            field[..., 2:] += (inputs[:, :n] @ weights).reshape(*w01.shape[:-1], 2).astype(np.float32)
            fitted[name] = weights.tolist()
            record(name, field, previous_name, previous)
            record(name + "-vs-W01", field, "Topo-DEM-W01", w01)
            if w02 is not None:
                record(name + "-vs-W02", field, "Topo-reference-W02", w02)
            previous_name, previous = name, field
    residual = (truth[..., 2:] - w01[..., 2:]).reshape(-1, 2)
    fit_folds = list(history)
    history[fold] = (inputs.T @ inputs / len(inputs), inputs.T @ residual / len(inputs))
    return dict(fit_folds=fit_folds, predictors=["relief_5x5", "relief_11x11", "east", "north",
                                                "along", "across"],
                calm_ms=.5, penalty=.1, coefficients=fitted, seconds=perf_counter() - started)



def regime_pilot(x, dates, grid, truth, predictions, b, six, eight, weights, wind_weights, reference,
                 prior_folds, fold, history, record, convex_weights):
    """Fit each regime on prior exterior forecasts, shrinking to the constant policy."""
    start = perf_counter()
    gfs = p.interpolate(x, grid)
    dem = grid["dem"]
    regime_axes = {
        "utc": (np.broadcast_to(p.utc_hour(dates)[:, None, None] // 6, truth.shape[:-1]), 4),
        "wind": (np.digitize(np.hypot(gfs[..., 2], gfs[..., 3]), [2., 5.]), 3),
        "elevation": (np.broadcast_to(np.digitize(dem, np.quantile(dem, [1/3, 2/3])),
                                      truth.shape[:-1]), 3),
    }
    members = (six, six, eight, eight)
    current = {}
    fitted = {}
    for axis, (regimes, bins) in regime_axes.items():
        output = None if reference is None else reference.copy()
        current[axis], fitted[axis] = {}, {}
        for group in range(bins):
            mask = regimes == group
            count = int(mask.sum())
            timestamps = int(np.count_nonzero(mask.any(axis=(1, 2))))
            if reference is not None and all(group in history.get(previous, {}).get(axis, {})
                                             for previous in prior_folds):
                anchors = [*weights[:2], *wind_weights]
                fitted[axis][group] = []
                for variable, names in enumerate(members):
                    grams = [[history[previous][axis][group][variable]] for previous in prior_folds]
                    vector, = convex_weights(grams, anchors[variable], penalty=.50)
                    fitted[axis][group].append(vector.tolist())
                    output[..., variable][mask] = sum(predictions[name][..., variable][mask] * np.float32(w)
                                                      for name, w in zip(names, vector))
            if timestamps < 24 or count < 10000:
                continue
            errors_b = b[mask].astype(np.float64) - truth[mask]
            scales = np.maximum(np.square(errors_b).mean(axis=0), 1e-12)
            moments = []
            for variable, names in enumerate(members):
                errors = np.column_stack([predictions[name][..., variable][mask] - truth[..., variable][mask]
                                          for name in names]).astype(np.float64)
                moments.append((errors.T @ errors) / (count * scales[variable]))
            current[axis][group] = moments
        if output is not None:
            record("Regime-" + axis, output, "B-variable-UV8", reference)
            record("Regime-" + axis + "-vs-B", output, "B", b)
    history[fold] = current
    return dict(fit_folds=prior_folds, seconds=perf_counter()-start, penalty=.5, min_hours=24,
                min_cells=10000, fitted=fitted,
                groups_with_support={axis: list(groups) for axis, groups in current.items()})
