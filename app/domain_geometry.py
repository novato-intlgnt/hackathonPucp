"""Validation of manually declared WGS84 territories."""

class TopologyUnavailable(Exception):
    pass


def geometry(value, kind):
    if (not isinstance(value, dict) or value.keys() != {"type", "coordinates"}
            or value["type"] != kind or not isinstance(value["coordinates"], list)):
        raise ValueError(f"Se requiere GeoJSON 2D {kind}.")
    polygon = kind == "Polygon"
    paths = value["coordinates"] if polygon else [value["coordinates"]]
    if not 1 <= len(paths) <= 16:
        raise ValueError("Se admiten entre 1 y 16 anillos.")
    total = 0
    for path in paths:
        if not isinstance(path, list) or len(path) < (4 if polygon else 2):
            raise ValueError("Faltan posiciones.")
        total += len(path)
        if total > 2000:
            raise ValueError("Se admiten hasta 2000 posiciones.")
        for pair in path:
            if (not isinstance(pair, list) or len(pair) != 2
                    or any(type(n) not in (int, float) or not -bound <= n <= bound
                           for n, bound in zip(pair, (180, 90)))):
                raise ValueError("Posición WGS84 fuera de rango o inválida.")
        if any(a == b or abs(a[0] - b[0]) >= 180 for a, b in zip(path, path[1:])):
            raise ValueError("Segmento nulo o cruce de antimeridiano.")
        if polygon and (path[0] != path[-1] or len({tuple(p) for p in path}) < 3):
            raise ValueError("Anillo abierto o sin tres vértices distintos.")
    if not polygon:
        return {"type": kind, "coordinates": [[float(x), float(y)] for x, y in paths[0]]}
    try:
        from shapely.geometry import Polygon
        from shapely.geometry.polygon import orient
    except ImportError:
        raise TopologyUnavailable from None
    shape = Polygon(paths[0], paths[1:])
    if not shape.is_valid or shape.area == 0:
        raise ValueError("Topología de pastura inválida.")
    oriented = orient(shape, sign=1.0)
    return {"type": kind, "coordinates": [
        [list(pair) for pair in ring.coords] for ring in (oriented.exterior, *oriented.interiors)
    ]}
