"""Deterministic evaluation of declared alternatives on a resident P02 replay."""

from datetime import datetime, timedelta
from itertools import product
from time import monotonic

from app.domain_geometry import TopologyUnavailable

ALGORITHM = "p03@1"
RULES = "p03-rules@1"
METRICS = ("temperature_c", "relative_humidity_pct", "wind_speed_m_s")
STEP = timedelta(hours=3)
MAX_TICKS = 24
MAX_OPTIONS = 8


class EvaluationTimeout(Exception):
    pass


def cell_support(replay, geometry):
    import numpy as np

    try:
        import shapely
    except ImportError as exc:
        raise TopologyUnavailable from exc

    shape = shapely.geometry.shape(geometry)
    west, south, east, north = shape.bounds
    x, y = replay.lon_edges, replay.lat_edges
    cols = np.flatnonzero((x[:-1] <= east) & (x[1:] >= west))
    rows = np.flatnonzero((y[:-1] <= north) & (y[1:] >= south))
    row, col = np.repeat(rows, cols.size), np.tile(cols, rows.size)
    cells = shapely.box(x[col], y[row], x[col + 1], y[row + 1])
    shapely.prepare(shape)
    if geometry["type"] == "Polygon":
        keep = shapely.covers(shape, cells)
        boundary = ~keep & shapely.intersects(shape, cells)
        keep[boundary] = shapely.area(shapely.intersection(shape, cells[boundary])) > 0
    else:
        keep = shapely.intersects(shape, cells)
        keep[keep] = shapely.length(shapely.intersection(shape, cells[keep])) > 0
    return (row[keep], col[keep]), bool(shapely.box(x[0], y[0], x[-1], y[-1]).covers(shape))



def statistics(values):
    if not len(values):
        return None
    return {name: dict(min=float(column.min()), max=float(column.max()),
                       mean=float(column.mean()), std=float(column.std()))
            for name, column in zip(METRICS, values.T, strict=True)}


def characterize(replay, support, ticks):
    import numpy as np

    (row, col), covered = support
    hours = [hour for hour in ticks if hour in replay.frames]
    missing = [hour for hour in ticks if hour not in replay.frames]
    frames = [replay.frames[hour] for hour in hours]
    fields = replay.fields[np.asarray(frames, dtype=np.intp)[:, None], row, col].astype(np.float64)
    valid = np.isfinite(fields).all(axis=-1)
    rh, kelvin, u, v = np.moveaxis(fields, -1, 0)
    values = np.stack((kelvin - 273.15, rh, np.hypot(u, v)), axis=-1)
    count = int(valid.sum())
    expected = len(ticks) * row.size
    status = "complete"
    if not row.size:
        status = "no_coverage"
    elif not count:
        status = "insufficient_data"
    elif not covered or count != expected:
        status = "partial"
    vector = None
    if count:
        east, north = float(u[valid].mean()), float(v[valid].mean())
        speed = float(np.hypot(east, north))
        direction = float(np.degrees(np.arctan2(-east, -north)) % 360) if speed else None
        vector = dict(u_m_s=east, v_m_s=north, speed_m_s=speed, direction_from_deg=direction)
    return dict(status=status, footprint_covers_geometry=covered, cell_count=int(row.size),
                cells=np.column_stack((row, col)).tolist(), valid_pairs=count,
                expected_pairs=int(expected), valid_pair_fraction=count / expected if expected else None,
                materialized_hours=hours, missing_hours=missing,
                valid_hours=int(valid.any(axis=1).sum()), metrics=statistics(values[valid]), mean_wind_vector=vector,
                by_hour=[dict(valid_at=hour, valid_cells=int(mask.sum()), metrics=statistics(samples[mask]))
                         for hour, mask, samples in zip(hours, valid, values, strict=True)])


def evaluate(replay, alternatives, records, criteria, deadline=None):
    # A GEOS call runs to completion. Check the budget between territories.
    if deadline is None:
        deadline = monotonic() + 5
    results = []
    geometry_cache = {}
    for option, territories in zip(alternatives, records, strict=True):
        first, last = map(datetime.fromisoformat, (option["from"], option["to"]))
        ticks = [(first + index * STEP).strftime("%Y-%m-%dT%H:%M:%SZ")
                 for index in range((last - first) // STEP + 1)]
        scopes = {}
        for scope, territory in territories.items():
            key = (scope, territory["id"], territory["version"])
            if key not in geometry_cache:
                geometry_cache[key] = cell_support(replay, territory["geometry"])
            scopes[scope] = characterize(replay, geometry_cache[key], ticks)
            if monotonic() >= deadline:
                raise EvaluationTimeout
        states = {item["status"] for item in scopes.values()}
        if len(states) == 1:
            status = next(iter(states))
        else:
            status = "partial" if any(item["valid_pairs"] for item in scopes.values()) else "insufficient_data"
        rules = apply_rules(status, scopes, option.get("constraints", []))
        if any(rule["outcome"] == "violated" for rule in rules):
            status = "constraint_unmet"
        results.append(dict(id=option["id"], status=status, territories=scopes, ticks=ticks, rules=rules))
    return dict(algorithm=ALGORITHM, rules_version=RULES, snapshot=replay.metadata,
                results=results, comparison=compare(alternatives, results, criteria))


def apply_rules(status, scopes, constraints):
    rules = [
        dict(id="references_current", outcome="met"),
        dict(id="complete_weather_support", outcome="met" if status == "complete" else "not_evaluable"),
    ]
    for constraint in constraints:
        sample = scopes.get(constraint["scope"])
        value = criterion_value(sample, constraint)
        if value is None:
            outcome = "not_evaluable"
        else:
            met = value <= constraint["limit"] if constraint["operator"] == "at_most" else value >= constraint["limit"]
            outcome = "met" if met else "violated"
        rules.append(dict(id="declared_limit", outcome=outcome, input=constraint, value=value))
    return rules


def criterion_value(sample, criterion):
    if sample and sample["status"] == "complete":
        return sample["metrics"][criterion["metric"]][criterion["statistic"]]
    return None


def compare(alternatives, results, criteria):
    eligible = {}
    exclusions = {}
    values = {}
    for option, result in zip(alternatives, results, strict=True):
        key = option["id"]
        vector = [criterion_value(result["territories"].get(item["scope"]), item) for item in criteria]
        values[key] = vector
        if (result["status"] != "complete" or None in vector
                or any(rule["outcome"] != "met" for rule in result["rules"])):
            exclusions[key] = "incomplete_or_constraint"
        else:
            eligible[key] = (option["herd"]["id"], len(result["ticks"]), tuple(result["territories"]))
    groups = set(eligible.values())
    frontier = []
    dominates = []
    status = "descriptive"
    if criteria and len(groups) > 1:
        status = "incomparable"
    elif criteria and len(eligible) >= 2:
        status = "pareto"
        vectors = {key: [v if item["direction"] == "minimize" else -v
                         for v, item in zip(values[key], criteria, strict=True)]
                   for key in eligible}
        for left, right in product(vectors, repeat=2):
            pairs = list(zip(vectors[left], vectors[right], strict=True))
            if all(x <= y for x, y in pairs) and any(x < y for x, y in pairs):
                dominates.append([left, right])
        dominated = {right for _, right in dominates}
        frontier = [key for key in eligible if key not in dominated]
    return dict(status=status, criteria=criteria, values=values, excluded=exclusions,
                frontier=frontier, dominates=dominates,
                selected=frontier[0] if len(frontier) == 1 and not exclusions else None)
