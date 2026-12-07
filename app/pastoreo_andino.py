"""Private Pastoreo Andino replay with frozen models and official inputs."""
import argparse
from pathlib import Path
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from weather_engine import (MODELS, OfficialReplayProvider, ROOT, WeatherService, canonical,
                            predictor, production, registration, uv8, verify)


def run(out, model=None):
    started = perf_counter()
    adapter = predictor(model)
    provider = OfficialReplayProvider(ROOT / "data")
    block = provider.acquire()
    targets = tuple(stamp for stamp in block.times if int(stamp[11:13]) % 3 == 0)
    prediction = WeatherService(provider, adapter, None).predict(targets)
    times = np.array([stamp[:13].replace("-", "").replace("T", "") for stamp in targets])
    out.mkdir(parents=True)
    np.savez_compressed(out / "pastoreo-andino.npz", times=times, prediction=prediction.fields,
                        source="Kaggle 2024 · replay privado", model=prediction.model,
                        version=prediction.version, input_sha256=prediction.input_sha256,
                        manifest_sha256=prediction.manifest_sha256)
    (out / "manifest.json").write_text(canonical(adapter.manifest), encoding="utf-8")
    seconds = perf_counter() - started
    uv8.write(out / "replay-cache.json", dict(seconds=seconds, hours=len(times), sha256=uv8.hashes(
        out, ["pastoreo-andino.npz"])["pastoreo-andino.npz"]))
    return prediction.fields, times, dict(wrf_lats=prediction.lats, wrf_lons=prediction.lons), prediction.model


def plot(out, target, field, times, grid, model="M03"):
    ix = np.flatnonzero(times == target)
    if len(ix) != 1:
        raise ValueError("Hora UTC ausente del replay (formato AAAAMMDDHH, cada tres horas)")
    _, temp, u, v = field[ix[0]].transpose(2, 0, 1)
    lat, lon = grid["wrf_lats"], grid["wrf_lons"]
    local = pd.to_datetime(target, format="%Y%m%d%H", utc=True).tz_convert("America/Lima")
    figure, axes = plt.subplots(1, 2, figsize=(9, 6), layout="constrained")
    for axis, values, label, palette in zip(axes, [temp-273.15, np.hypot(u, v)],
                                           ["Temperatura (°C)", "Viento (m/s)"], ["coolwarm", "viridis"]):
        image = axis.pcolormesh(lon, lat, values, cmap=palette, shading="auto")
        axis.set(xlabel="Longitud", ylabel="Latitud", title=label)
        figure.colorbar(image, ax=axis)
    figure.suptitle(f"Pastoreo Andino · {local:%d/%m/%Y %H:%M} Lima\n{model} · Reconstrucción histórica privada")
    figure.savefig(out / "pastoreo-andino.png", dpi=120)
    plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="Directorio privado nuevo")
    parser.add_argument("--model", help="Identificador registrado, por ejemplo M02@1")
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
            verify(data, {"static.npz": uv8.read(uv8.CONFIG)["input_sha256"]["static.npz"]})
            grid = uv8.audit.load_npz(data / "static.npz")
            with np.load(cache, allow_pickle=False) as saved:
                model = saved["model"].item()
                key, entry = registration(args.model)
                revision = saved["version"].item() if "version" in saved else "1"
                if key != f"{model}@{revision}":
                    raise ValueError("La caché pertenece a otra versión del modelo")
                if "version" not in saved and saved["sha256"].item() != production.POLICY["csv_sha256"].get(
                        MODELS.get(model)):
                    raise ValueError("La caché histórica corresponde a otra receta")
                if "input_sha256" in saved and saved["input_sha256"].item() != OfficialReplayProvider(data).acquire().fingerprint:
                    raise ValueError("La caché corresponde a otro contexto")
                if "manifest_sha256" in entry and ("manifest_sha256" not in saved or
                        entry["manifest_sha256"] != saved["manifest_sha256"].item()):
                    raise ValueError("La caché corresponde a otro manifiesto")
                if "manifest_sha256" in saved and uv8.hashes(args.out, ["manifest.json"])[
                        "manifest.json"] != saved["manifest_sha256"].item():
                    raise ValueError("La caché corresponde a otra versión")
                field, times = saved["prediction"], saved["times"]
        else:
            field, times, grid, model = run(args.out, args.model)
        plot(args.out, args.time or times[0], field, times, grid, model)
    except (ValueError, OSError, AssertionError) as error:
        parser.exit(1, f"Replay meteorológico: {error}\n")
