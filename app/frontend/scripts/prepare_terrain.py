"""Build the local Copernicus Terrarium pilot and verify PNG quantization and seams.

uv run --no-project --with rasterio==1.5.2 --with pillow==13.0.0 python app/frontend/scripts/prepare_terrain.py SOURCE OUTPUT
"""

import argparse
from hashlib import file_digest
import json
from math import pi
from pathlib import Path

import numpy as np
from PIL import Image
import rasterio
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject, transform_bounds

ZOOM, X, Y, SIZE = 13, 2466, 4405, 256
WORLD = 2 * pi * 6378137
TILE = WORLD / 2**ZOOM
WEST, NORTH = -WORLD / 2 + X * TILE, WORLD / 2 - Y * TILE
EXTENT = WEST, NORTH - 2 * TILE, WEST + 2 * TILE, NORTH
SOURCE_HASHES = {
    "d94c9751c2b1aeaf1d4d6f47dd6e544397a2b635267c4cb18c72e43491a678e6": "GLO-30",
    "533998d4acf8f2c9db3464a967f4cd9733db983a684aae982c758c46b3859635": "GLO-90",
}
ATTRIBUTION = (
    "Contains modified Copernicus DEM data distributed through the Registry of Open Data on AWS. "
    "© DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, "
    "provided under COPERNICUS by the European Union and ESA; all rights reserved."
)


def prepare(source, output):
    with source.open("rb") as file:
        digest = file_digest(file, "sha256").hexdigest()
    if digest not in SOURCE_HASHES:
        raise ValueError("Fuente fuera del piloto autorizado.")
    elevations = np.full((2 * SIZE, 2 * SIZE), np.nan, dtype="float64")
    with rasterio.open(source) as dem:
        if dem.crs.to_epsg() != 4326:
            raise ValueError("Se requiere WGS84.")
        reproject(rasterio.band(dem, 1), elevations, dst_crs="EPSG:3857", dst_nodata=np.nan,
                  dst_transform=from_bounds(*EXTENT, 2 * SIZE, 2 * SIZE), resampling=Resampling.bilinear)
        source_metadata = dict(resolution=dem.res, bounds=tuple(dem.bounds), tags=dem.tags())
    if not np.isfinite(elevations).all():
        raise ValueError("El territorio contiene celdas sin elevación.")
    encoded = np.rint((elevations + 32768) * 256).astype(np.int64)
    if not ((0 <= encoded) & (encoded < 2**24)).all():
        raise ValueError("Elevaciones fuera del rango Terrarium.")
    decoded = np.empty_like(elevations)
    byte_count = 0
    for row in range(2):
        for col in range(2):
            ys, xs = slice(row * SIZE, (row + 1) * SIZE), slice(col * SIZE, (col + 1) * SIZE)
            tile = encoded[ys, xs]
            rgb = np.stack((tile >> 16, (tile >> 8) & 255, tile & 255), axis=-1).astype("uint8")
            dest = output / str(ZOOM) / str(X + col) / f"{Y + row}.png"
            dest.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(rgb).save(dest, optimize=True)
            r, g, b = np.asarray(Image.open(dest)).astype("float64").transpose(2, 0, 1)
            decoded[ys, xs] = r * 256 + g + b / 256 - 32768
            byte_count += dest.stat().st_size
    error = float(np.max(np.abs(decoded - elevations)))
    seam = max(float(np.max(np.abs(np.diff(decoded, axis=axis) - np.diff(elevations, axis=axis))))
               for axis in (0, 1))
    assert error <= 1 / 512 and seam <= 1 / 256
    manifest = dict(bounds=transform_bounds("EPSG:3857", "EPSG:4326", *EXTENT), zoom=ZOOM,
                    product=SOURCE_HASHES[digest], edition="2021", source_sha256=digest, source=source_metadata,
                    vertical_datum="EGM2008", attribution=ATTRIBUTION, bytes=byte_count,
                    min_m=float(elevations.min()), max_m=float(elevations.max()),
                    max_decode_error_m=error, max_neighbor_delta_error_m=seam)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.source, args.output)
