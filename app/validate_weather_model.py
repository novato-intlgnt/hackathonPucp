"""Validate a registered candidate against its own private historical reference."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from weather_engine import (ROOT, OfficialReplayProvider, WeatherService, canonical,
                            predictor, verify)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="Identidad explícita modelo@versión")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if "@" not in args.model:
        parser.error("Indicar modelo@versión")
    started = perf_counter()
    model = predictor(args.model, candidate=True)
    manifest = model.manifest
    reference = manifest["historical_reference"]
    runs = ROOT / ".local-runs"
    path = reference["path"]
    verify(runs, {path: manifest["artifacts"][path]})
    atol = reference["atol"]
    if not np.isfinite(atol) or atol < 0:
        raise ValueError("Tolerancia científica inválida")
    provider = OfficialReplayProvider(ROOT / "data")
    with np.load(runs / path, allow_pickle=False) as expected:
        result = WeatherService(provider, model, None).predict(tuple(expected["times"]))
        if result.input_sha256 != expected["input_sha256"].item():
            raise ValueError("La referencia corresponde a otro contexto")
        np.testing.assert_array_equal(result.lats, expected["lats"])
        np.testing.assert_array_equal(result.lons, expected["lons"])
        if expected["fields"].shape != result.fields.shape:
            raise ValueError("Dimensiones de referencia incompatibles")
        np.testing.assert_allclose(result.fields, expected["fields"], atol=atol, rtol=0, equal_nan=False)
        error = float(np.max(np.abs(result.fields - expected["fields"])))
    report = dict(model=args.model, mode="historical", manifest_sha256=result.manifest_sha256,
                  input_sha256=result.input_sha256, max_abs_error=error, atol=atol,
                  seconds=perf_counter() - started,
                  checks=dict(integrity="pass", contract="pass", scientific_parity="pass"))
    with args.out.open("x", encoding="utf-8") as stream:
        stream.write(canonical(report))


if __name__ == "__main__":
    main()
