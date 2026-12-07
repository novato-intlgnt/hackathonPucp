"""Physical weather contracts and private inference for Pastoreo Andino."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256, file_digest
from importlib.metadata import version
from importlib import import_module
import json
import os
from threading import Lock
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from typing import Protocol

import numpy as np
import torch

import phase08b_sk02 as sk02
import phase08c_production as production

uv8 = sk02.uv8
ROOT = uv8.ROOT
CONFIG = ROOT / "experiments/configs/product_weather.json"
REGISTRY = ROOT / "experiments/configs/weather_models.json"
MODELS = {"M03": "B", "M02": "C", "M00": "A"}
VARIABLES = ("RH", "T", "U", "V")
UNITS = ("%", "K", "m/s", "m/s")
GFS_LATS = np.arange(-7.25, -11.5, -0.25)
GFS_LONS = np.arange(-79, -75.75, 0.25)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def immutable(values):
    values = np.ascontiguousarray(values)
    return np.frombuffer(values.tobytes(), dtype=values.dtype).reshape(values.shape)


def utc_hours(times):
    times = tuple(times)
    if not times or tuple(sorted(set(times))) != times:
        raise ValueError("Se requieren horas UTC únicas y crecientes")
    for stamp in times:
        if datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").strftime("%Y-%m-%dT%H:00:00Z") != stamp:
            raise ValueError(f"Hora UTC inválida: {stamp}")
    return times


def iso(stamp):
    return datetime.strptime(stamp, "%Y%m%d%H").strftime("%Y-%m-%dT%H:00:00Z")


@dataclass(frozen=True)
class WeatherBlock:
    fields: np.ndarray
    times: tuple[str, ...]
    lats: np.ndarray
    lons: np.ndarray
    provider: str
    mode: str
    provenance: str  # JSON canónico con snapshot, producto y transformaciones.
    acquired_at: str | None = None
    issued_at: str | None = None
    cycle: str | None = None
    horizon_hours: tuple[int, ...] | None = None
    valid_until: str | None = None
    warnings: tuple[str, ...] = ()
    missing_times: tuple[str, ...] = field(init=False)
    fingerprint: str = field(init=False)

    def __post_init__(self):
        times = utc_hours(self.times)
        values = np.asarray(self.fields)
        if (values.dtype not in (np.float32, np.float64)
                or values.shape != (len(times), 17, 13, 4)
                or not np.isfinite(values).all()
                or np.any((values[..., 0] < 0) | (values[..., 0] > 100))
                or np.any(values[..., 1] <= 0)):
            raise ValueError("Campos GFS inválidos para RH/T/U/V en %, K, m/s, m/s")
        if not np.array_equal(self.lats, GFS_LATS) or not np.array_equal(self.lons, GFS_LONS):
            raise ValueError("Coordenadas GFS incompatibles con la grilla congelada")
        if self.mode not in ("historical", "live", "demo") or not self.provider:
            raise ValueError("Identidad de adquisición inválida")
        provenance = json.loads(self.provenance)
        if not isinstance(provenance, dict) or not provenance.get("snapshot"):
            raise ValueError("Snapshot de adquisición requerido")
        horizon = None if self.horizon_hours is None else tuple(self.horizon_hours)
        if horizon is not None and (len(horizon) != len(times) or
                                    any(type(hour) is not int or hour < 0 for hour in horizon)):
            raise ValueError("Horizonte inválido")
        for stamp in (self.acquired_at, self.issued_at, self.valid_until):
            if stamp is not None and datetime.fromisoformat(stamp).utcoffset() != timezone.utc.utcoffset(None):
                raise ValueError("Los metadatos temporales deben expresarse en UTC")
        if self.issued_at is not None and horizon is not None:
            issued = datetime.fromisoformat(self.issued_at)
            if any((datetime.fromisoformat(t) - issued).total_seconds() != h * 3600
                   for t, h in zip(times, horizon)):
                raise ValueError("Los horizontes deben corresponder a la emisión")
        available = np.array([stamp[:-1] for stamp in times], dtype="datetime64[h]")
        span = np.arange(available[0], available[-1] + np.timedelta64(1, "h"), dtype="datetime64[h]")
        missing = tuple(f"{stamp}:00:00Z" for stamp in np.setdiff1d(span, available).astype(str))
        for name, value in (("times", times), ("fields", immutable(values)),
                            ("lats", immutable(GFS_LATS)), ("lons", immutable(GFS_LONS)),
                            ("missing_times", missing), ("horizon_hours", horizon),
                            ("warnings", tuple(self.warnings)), ("provenance", canonical(provenance))):
            object.__setattr__(self, name, value)
        metadata = canonical(self.metadata())
        h = sha256(metadata.encode())
        for array in (self.fields, self.lats, self.lons):
            h.update(array.dtype.str.encode())
            h.update(array.tobytes())
        object.__setattr__(self, "fingerprint", h.hexdigest())

    def metadata(self):
        return dict(times=self.times, provider=self.provider, mode=self.mode,
                    provenance=json.loads(self.provenance), acquired_at=self.acquired_at,
                    issued_at=self.issued_at, cycle=self.cycle, horizon_hours=self.horizon_hours,
                    valid_until=self.valid_until, warnings=self.warnings, missing_times=self.missing_times,
                    variables=VARIABLES, units=UNITS, orientation="north_to_south,west_to_east")


@dataclass(frozen=True)
class WeatherPrediction:
    fields: np.ndarray
    times: tuple[str, ...]
    lats: np.ndarray
    lons: np.ndarray
    model: str
    version: str
    manifest_sha256: str
    input_sha256: str
    source: str
    coverage: float
    warnings: tuple[str, ...]
    valid_until: str | None
    operational_status: str = "private_replay"


class WeatherPredictor(Protocol):
    manifest: dict
    def predict(self, block: WeatherBlock, target_times: tuple[str, ...]) -> WeatherPrediction: ...


class WeatherProvider(Protocol):
    def acquire(self) -> WeatherBlock: ...


def verify(root, pins):
    for name, expected in pins.items():
        path = root / name
        if not path.is_file():
            raise FileNotFoundError(f"Falta dependencia meteorológica: {path}")
        if digest(path) != expected:
            raise ValueError(f"SHA-256 incompatible: {path}")


class OfficialReplayProvider:
    def __init__(self, data):
        self.data = data

    def acquire(self):
        cfg = uv8.read(uv8.CONFIG)
        pins = {name: cfg["input_sha256"][name] for name in ("test.npz", "static.npz")}
        verify(self.data, pins)
        test = uv8.audit.load_npz(self.data / "test.npz", "X", "times")
        grid = uv8.audit.load_npz(self.data / "static.npz")
        return WeatherBlock(test["X"], tuple(map(iso, test["times"])), grid["gfs_lats"],
                            grid["gfs_lons"], "Kaggle", "historical",
                            canonical(dict(snapshot=pins["test.npz"], product="GFS oficial 2024",
                                           static_sha256=pins["static.npz"], access="privado")))


class FrozenPredictor:
    def __init__(self, name, data=ROOT / "data", runs=ROOT / ".local-runs"):
        self.name = name
        self.recipe = MODELS[name]
        cfg = self.cfg = uv8.read(uv8.CONFIG)
        inputs = {key: cfg["input_sha256"][key] for key in ("train.npz", "test.npz", "static.npz")}
        verify(data, {"train.npz": inputs["train.npz"]})
        self.official = OfficialReplayProvider(data).acquire()
        self.train = uv8.audit.load_npz(data / "train.npz", "X", "times")
        self.grid = uv8.audit.load_npz(data / "static.npz")
        uv8.p.check_grid(self.grid)

        base = runs / "phase08b-production/bundles"
        frozen = runs / "phase08/full"
        self.wind = runs / "phase08b-production-v2/bundles"
        self.folders = uv8.resolve_b(base, frozen, cfg)
        pins = uv8.read(CONFIG)["sk02_artifacts"]
        verify(runs, pins)
        artifacts = dict(pins)
        for member, folder in self.folders.items():
            for filename, checksum in cfg["b_hashes"][member].items():
                artifacts[(folder / filename).relative_to(runs).as_posix()] = checksum
        directory = runs / "phase08c-production"
        verify(directory, {"manifest.sha256": production.POLICY["manifest_sha256"]})
        regional_pins = {name: checksum for checksum, name in
                         (line.split() for line in (directory / "manifest.sha256").read_text().splitlines())}
        weights = production.WEIGHTS[self.recipe]
        expected = {f"{member}/{filename}" for member in tuple(weights)[1:]
                    for filename in (*production.FILES, "training.json", "policy.json")}
        expected.update(("Z06.npz", "Z06.json"))
        verify(directory, {name: regional_pins[name] for name in sorted(expected)})
        artifacts.update({f"phase08c-production/{name}": regional_pins[name] for name in expected})

        archive = runs / "phase08b-production-sk02"
        self.policy = uv8.read(archive / "policy.json")
        self.stat = uv8.read(uv8.previous.CONFIG)["statistics"]
        policy_inputs = {name: entry["sha256"] for name, entry in self.policy["input_hashes"].items()}
        if self.policy != dict(climate="half15", cutoff="last training timestamp + one hour",
                               statistics=self.stat, weights=cfg["weights"]["UV8_UTC"],
                               fallback=cfg["weights"]["UV8"], input_hashes=self.policy["input_hashes"]) \
                or policy_inputs != cfg["input_sha256"]:
            raise ValueError("Política SK02 incompatible")

        sources = [*(ROOT / name for name in uv8.read(CONFIG)["code_paths"]),
                   CONFIG, uv8.CONFIG, uv8.previous.CONFIG, ROOT / "experiments/configs/production.json",
                   ROOT / "experiments/configs/phase08c.json", ROOT / "uv.lock", ROOT / "pyproject.toml"]
        self.manifest = dict(schema=1, model=name, version="1", contract="weather-v1",
                             weights=weights, inputs=inputs, artifacts=artifacts,
                             production_manifest_sha256=production.POLICY["manifest_sha256"],
                             sk02_member_order=uv8.MEMBERS, sk02_policy=self.policy,
                             code_and_config={p.relative_to(ROOT).as_posix(): digest(p) for p in sources},
                             dependencies={p: version(p) for p in ("numpy", "pandas", "torch")},
                             python=sys.version.split()[0], device="cpu", variables=VARIABLES, units=UNITS,
                             temporal_policy=dict(targets="official UTC multiples of 3",
                                                  regional="T00 with last two training frames and frozen lag policy",
                                                  statistical="frozen train X/times then query, exact UTC lags",
                                                  sk02_neural="member config and query-only context"),
                             operations=["SK02 by 6-hour UTC group", "weighted float64 blend",
                                         "Z06 complete replacement at valid 00 UTC", "clip RH"],
                             references={"train.npz": "X and times, all 2935 official fit hours; no Y",
                                         "statistics.npz": "Ridge EOF, original Kernel and climatologies",
                                         "sk02.npz": "Kernel targets, mean, dates and half15 climatologies"},
                             provenance="Official challenge inputs and locally fitted frozen bundles",
                             permission="Private local use; redistribution pending")
        self.manifest_sha256 = sha256(canonical(self.manifest).encode()).hexdigest()
        torch.set_num_threads(4)
        self.devices = dict.fromkeys(uv8.NETS, "cpu")
        self.loaded = {member: uv8.cnn.load_bundle(self.folders[member], "cpu") for member in uv8.NETS}
        self.loaded.update({member: uv8.load_wind(self.wind / member, cfg, device="cpu") for member in uv8.WIND})
        self.loaded["statistical"] = uv8.previous.load_stats(self.folders["statistical"], self.stat)
        self.kernel = uv8.audit.load_npz(archive / "sk02.npz")
        z06 = uv8.audit.load_npz(directory / "Z06.npz")
        self.z06 = tuple(z06[f"arr_{i}"] for i in range(3))
        self.regional = {member: production.load_regional(directory / member, member, self.grid)
                         for member in tuple(weights)[1:]}
        self._fields = None
        self._lock = Lock()

    def predict(self, block, target_times):
        if block.fingerprint != self.official.fingerprint:
            raise ValueError("Inferencia habilitada solo para el snapshot oficial de replay; GFS externo pendiente")
        targets = utc_hours(target_times)
        stamps = np.array([datetime.fromisoformat(t).strftime("%Y%m%d%H") for t in block.times])
        rows = np.flatnonzero(uv8.p.utc_hour(stamps) % 3 == 0)
        eligible = tuple(block.times[i] for i in rows)
        if not set(targets).issubset(eligible):
            raise ValueError("Objetivo ausente o fuera de las horas elegibles del replay")
        with self._lock:
            if self._fields is None:
                test = dict(X=block.fields, times=stamps)
                sk, _ = sk02.physical(self.train, test, self.folders, self.wind, self.cfg,
                                     self.stat, self.policy, self.kernel, self.devices, loaded=self.loaded)
                members = {name: production.predict_regional(bundle, self.train, test, rows)[0]
                           for name, bundle in self.regional.items()}
                midnight = uv8.p.utc_hour(stamps[rows]) == 0
                replacement = production.predict_local_ridge(
                    production.corners(block.fields[rows][midnight], self.grid), self.z06)
                values = production.blend(self.recipe, sk[rows], members, midnight, replacement)
                values[..., 0] = np.clip(values[..., 0], 0, 100)
                if not np.isfinite(values).all():
                    raise ValueError("Predicción física no finita")
                self._fields = immutable(values)
        selected = [eligible.index(stamp) for stamp in targets]
        return WeatherPrediction(immutable(self._fields[selected]), targets,
                                 immutable(self.grid["wrf_lats"]), immutable(self.grid["wrf_lons"]),
                                 self.name, "1", self.manifest_sha256, block.fingerprint,
                                 canonical(block.metadata()), 1.0,
                                 (*block.warnings, "Replay privado, sin validación operacional"),
                                 block.valid_until)


MODES = {"historical", "demo", "live"}
CHECKS = {"integrity", "contract", "normalization_reconstruction", "scientific_parity",
          "chronology", "latency_memory", "operational_compatibility", "product_regression"}


def registration(model=None, mode="historical", *, registry=REGISTRY, candidate=False):
    config = uv8.read(registry)
    if mode not in MODES:
        raise ValueError(f"Modo meteorológico desconocido: {mode}")
    key = config["active"].get(mode) if model is None else model
    key = config["aliases"].get(key, key)
    entry = config["models"].get(key)
    if entry is None or entry["contract"] != "weather-v1":
        raise ValueError(f"Modelo meteorológico no disponible para el contrato: {key}")
    if not candidate:
        approval = entry["approvals"].get(mode)
        if approval is None:
            raise ValueError(f"Modelo sin aprobación para {mode}: {key}")
        if approval != "legacy-replay":
            verify(ROOT, {approval["report"]: approval["sha256"]})
            report = uv8.read(ROOT / approval["report"])
            required = {name: "pass" for name in CHECKS}
            if (report["model"] != key or report["manifest_sha256"] != entry["manifest_sha256"]
                    or report["mode"] != mode or report["checks"] != required
                    or set(report["evidence"]) != CHECKS or not all(report["evidence"].values())):
                raise ValueError(f"Evidencia de aprobación incompatible: {key}")
            for pins in report["evidence"].values():
                verify(ROOT, pins)
        elif (mode != "historical" or entry["adapter"] != "frozen"
              or key not in ("M03@1", "M02@1")):
            raise ValueError("La aprobación histórica inicial solo cubre los modelos congelados")
    return key, entry


def predictor(model=None, *, mode="historical", registry=REGISTRY, candidate=False, **paths):
    key, entry = registration(model, mode, registry=registry, candidate=candidate)
    name, revision = key.rsplit("@", 1)
    if entry["adapter"] == "frozen":
        if name not in MODELS or revision != "1":
            raise ValueError(f"Identidad congelada desconocida: {key}")
        return FrozenPredictor(name, **paths)
    verify(ROOT, {entry["manifest"]: entry["manifest_sha256"]})
    manifest = uv8.read(ROOT / entry["manifest"])
    if (ROOT / entry["manifest"]).read_bytes() != canonical(manifest).encode():
        raise ValueError("El manifiesto debe ser JSON canónico UTF-8")
    expected = dict(model=name, version=revision, contract=entry["contract"])
    if any(manifest.get(field) != value for field, value in expected.items()):
        raise ValueError(f"Identidad de manifiesto incompatible: {key}")
    for group, root in (("inputs", paths.get("data", ROOT / "data")),
                        ("artifacts", paths.get("runs", ROOT / ".local-runs")),
                        ("code_and_config", ROOT)):
        if not manifest[group]:
            raise ValueError(f"Manifiesto sin dependencias declaradas: {group}")
        verify(root, manifest[group])
    module, factory = entry["adapter"].split(":")
    adapter = getattr(import_module(module), factory)(manifest, **paths)
    return ScopedPredictor(adapter, manifest, mode)


@dataclass(frozen=True)
class ScopedPredictor:
    adapter: WeatherPredictor
    manifest: dict
    mode: str

    def predict(self, block, target_times):
        if block.mode != self.mode:
            raise ValueError(f"El adaptador está habilitado para {self.mode}")
        return self.adapter.predict(block, target_times)


class FieldStore:
    def __init__(self, directory):
        self.directory = directory

    def save(self, prediction):
        metadata = {key: value for key, value in vars(prediction).items()
                    if key not in ("fields", "lats", "lons")}
        identity = sha256(canonical(metadata).encode()).hexdigest()
        destination = self.directory / f"{identity}.npz"
        self.directory.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self.directory, suffix=".npz", delete=False) as stream:
            temporary = Path(stream.name)
            try:
                np.savez_compressed(stream, fields=prediction.fields, lats=prediction.lats,
                                    lons=prediction.lons, metadata=canonical(metadata))
                stream.close()
                os.replace(temporary, destination)
            finally:
                stream.close()
                temporary.unlink(missing_ok=True)
        return destination


class WeatherService:
    def __init__(self, provider: WeatherProvider, model: WeatherPredictor, store: FieldStore | None):
        self.provider = provider
        self.model = model
        self.store = store

    def predict(self, target_times):
        block = self.provider.acquire()
        targets = utc_hours(target_times)
        result = self.model.predict(block, targets)
        manifest = self.model.manifest
        if (result.model != manifest["model"] or result.version != manifest["version"]
                or result.manifest_sha256 != sha256(canonical(manifest).encode()).hexdigest()
                or result.input_sha256 != block.fingerprint or result.times != targets
                or not set(targets).issubset(block.times)
                or result.fields.shape != (len(targets), 70, 35, 4)
                or not np.issubdtype(result.fields.dtype, np.floating)
                or not np.isfinite(result.fields).all()
                or np.any((result.fields[..., 0] < 0) | (result.fields[..., 0] > 100))
                or np.any(result.fields[..., 1] <= 0)
                or result.lats.shape != (70,) or result.lons.shape != (35,)
                or not np.all(np.diff(result.lats) > 0) or not np.all(np.diff(result.lons) > 0)):
            raise ValueError("Predicción incompatible con el contrato meteorológico")
        if self.store is not None:
            self.store.save(result)
        return result
