"""Private Pastoreo Andino replay with the frozen M03 model and official inputs."""
import argparse
from pathlib import Path
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import phase08b_sk02 as sk02
from phase08c_m03_reproduction import FROZEN_M03_SHA256
from phase08c_production import blend, corners, infer, predict_local_ridge, uv8


def run(out):
    tick = perf_counter()
    data, runs = uv8.ROOT / "data", uv8.ROOT / ".local-runs"
    production = runs / "phase08c-production"
    manifest = production / "manifest.sha256"
    if uv8.hashes(production, [manifest.name])[manifest.name] != "47cebf25e2f52949cb36024bd05cc4b29c532269c441e2cac3bf80dcd518d711":
        raise ValueError("El manifiesto congelado de M03 cambió")
    entries = dict(tuple(reversed(line.split(maxsplit=1))) for line in manifest.read_text().splitlines())
    if uv8.hashes(production, entries) != entries:
        raise ValueError("Los artefactos locales de M03 cambiaron")
    uv8.inputs(data, uv8.read(uv8.CONFIG))
    out.mkdir(parents=True)
    archive = runs / "phase08b-production-sk02"
    sk, times = sk02.run(data, runs / "phase08b-production/bundles", runs / "phase08/full",
                         runs / "phase08b-production-v2/bundles", out / "sk02", archive / "sk02.npz")
    train = uv8.audit.load_npz(data / "train.npz", "X", "times")
    test = uv8.audit.load_npz(data / "test.npz", "X", "times")
    grid = uv8.audit.load_npz(data / "static.npz")
    np.testing.assert_array_equal(times, test["times"])
    keep = uv8.p.utc_hour(times) % 3 == 0
    times = times[keep]
    zero = uv8.p.utc_hour(times) == 0
    members = {}
    for name in ("C02", "C03"):
        members[name], stamps = infer(production / name, name, train, test, grid)
        np.testing.assert_array_equal(times, stamps)
    with np.load(production / "Z06.npz", allow_pickle=False) as z:
        midnight = predict_local_ridge(corners(test["X"][keep][zero], grid),
                                       tuple(z[f"arr_{i}"] for i in range(3)))
    field = blend("B", sk[keep], members, zero, midnight)
    field[..., 0] = field[..., 0].clip(0, 100)
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    validation = uv8.export_csv(out / "m03-regression.csv", template, field, times)
    if validation["csv_sha256"] != FROZEN_M03_SHA256:
        raise ValueError("El replay no reproduce el CSV congelado")
    seconds = perf_counter() - tick
    np.savez_compressed(out / "pastoreo-andino.npz", times=times, prediction=field,
                        source="Kaggle 2024 · replay privado", model="M03", sha256=FROZEN_M03_SHA256)
    uv8.write(out / "replay-cache.json", dict(seconds=seconds, hours=len(times), sha256=uv8.hashes(
        out, ["pastoreo-andino.npz"])["pastoreo-andino.npz"]))
    return field, times, grid, seconds


def plot(out, target, field, times, grid):
    ix = np.flatnonzero(times == target)
    if len(ix) != 1:
        raise ValueError("Hora UTC ausente del replay (formato AAAAMMDDHH, cada tres horas)")
    rh, temp, u, v = field[ix[0]].transpose(2, 0, 1)
    lat, lon = grid["wrf_lats"], grid["wrf_lons"]
    local = pd.to_datetime(target, format="%Y%m%d%H", utc=True).tz_convert("America/Lima")
    figure, axes = plt.subplots(1, 2, figsize=(9, 6), layout="constrained")
    for axis, values, label, palette in zip(axes, [temp-273.15, np.hypot(u, v)],
                                           ["Temperatura (°C)", "Viento (m/s)"], ["coolwarm", "viridis"]):
        image = axis.pcolormesh(lon, lat, values, cmap=palette, shading="auto")
        axis.set(xlabel="Longitud", ylabel="Latitud", title=label)
        figure.colorbar(image, ax=axis)
    figure.suptitle(f"Pastoreo Andino · {local:%d/%m/%Y %H:%M} Lima\nM03 · Reconstrucción histórica privada")
    figure.savefig(out / "pastoreo-andino.png", dpi=120)
    plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="Directorio privado nuevo")
    parser.add_argument("--time", help="Hora UTC AAAAMMDDHH")
    parser.add_argument("--cached", action="store_true", help="Reusar una reconstrucción local validada")
    args = parser.parse_args()
    try:
        if args.cached:
            cache = args.out / "pastoreo-andino.npz"
            evidence = uv8.read(args.out / "replay-cache.json")
            if evidence["sha256"] != uv8.hashes(args.out, [cache.name])[cache.name]:
                raise ValueError("La caché del replay cambió")
            data = uv8.ROOT / "data"
            uv8.inputs(data, uv8.read(uv8.CONFIG))
            grid = uv8.audit.load_npz(data / "static.npz")
            with np.load(cache, allow_pickle=False) as saved:
                if saved["sha256"].item() != FROZEN_M03_SHA256:
                    raise ValueError("La caché corresponde a otra versión")
                field, times = saved["prediction"], saved["times"]
        else:
            field, times, grid, _ = run(args.out)
        plot(args.out, args.time or times[0], field, times, grid)
    except (ValueError, OSError, AssertionError) as error:
        parser.exit(1, f"Replay M03: {error}\n")
