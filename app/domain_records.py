"""Validated management record inputs."""

from datetime import UTC, datetime
import re


def record_input(payload):
    common = {"id", "kind", "observed_at"}
    if not isinstance(payload, dict):
        raise ValueError("Se requiere un registro de manejo.")
    kind = payload.get("kind")
    observed = payload.get("observed_at")
    if not isinstance(observed, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", observed
    ):
        raise ValueError("observed_at requiere fecha, hora y zona explícitas.")
    try:
        observed = datetime.fromisoformat(observed).astimezone(UTC).isoformat(timespec="microseconds")
    except (ValueError, OverflowError):
        raise ValueError("observed_at inválido.") from None
    row = dict(id=payload.get("id"), kind=kind, observed_at=observed.replace("+00:00", "Z"))
    if kind == "count" and payload.keys() == common | {"head_count", "base_version"}:
        count, base = payload["head_count"], payload["base_version"]
        if type(count) is int and 0 <= count <= 2_147_483_647 and type(base) is int and base > 0:
            return row | {"head_count": count}, base
    if kind == "observation" and payload.keys() == common | {"text"}:
        value = payload["text"]
        if (isinstance(value, str) and 1 <= len(value.strip()) <= 1000
                and all(char.isprintable() or char in "\n\r\t" for char in value)):
            return row | {"text": value.strip()}, None
    raise ValueError("Campos de manejo inválidos.")
