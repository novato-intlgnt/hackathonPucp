"""Open-Meteo GFS acquisition for compatibility checks."""

from datetime import date, datetime, timezone
from hashlib import sha256
import json
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

from weather_engine import GFS_LATS, GFS_LONS, WeatherBlock, canonical, utc_hours

FORECAST = "https://api.open-meteo.com/v1/forecast"
ARCHIVE = "https://historical-forecast-api.open-meteo.com/v1/forecast"
HOURLY = {"relative_humidity_2m": "%", "temperature_2m": "°C",
          "wind_speed_10m": "m/s", "wind_direction_10m": "°"}


def fetch(url, params):
    with urlopen(f"{url}?{urlencode(params)}", timeout=30) as response:
        return json.load(response)


class OpenMeteoProvider:
    def __init__(self, *, forecast_hours=48, past_hours=2, start_date=None, end_date=None, request=fetch):
        if (type(forecast_hours) is not int or not 1 <= forecast_hours <= 384
                or type(past_hours) is not int or not 0 <= past_hours <= 24):
            raise ValueError("Horizonte de adquisición inválido")
        if end_date is not None and start_date is None:
            raise ValueError("Se requiere fecha inicial")
        self.endpoint = ARCHIVE if start_date is not None else FORECAST
        self.mode = "historical" if start_date is not None else "live"
        self.params = dict(models="ncep_gfs025", timezone="GMT", cell_selection="nearest",
                           elevation="nan", wind_speed_unit="ms", hourly=",".join(HOURLY))
        if start_date is not None:
            start, end = date.fromisoformat(start_date), date.fromisoformat(end_date or start_date)
            if not 0 <= (end - start).days <= 6:
                raise ValueError("Solicite un bloque histórico de hasta siete días")
            self.params.update(start_date=start.isoformat(), end_date=end.isoformat())
        else:
            self.params["forecast_hours"] = forecast_hours
            if past_hours:
                self.params["past_hours"] = past_hours
        self.request = request

    def acquire(self):
        points = [(float(lat), float(lon)) for lat in GFS_LATS for lon in GFS_LONS]
        series, returned = [], []
        verified_times = None
        responses = sha256()
        for offset in range(0, len(points), 50):
            sub = points[offset:offset + 50]
            params = self.params | dict(latitude=",".join(str(lat) for lat, _ in sub),
                                        longitude=",".join(str(lon) for _, lon in sub),
                                        elevation=",".join(["nan"] * len(sub)))
            payload = self.request(self.endpoint, params)
            if not isinstance(payload, list) or len(payload) != len(sub):
                raise ValueError("Respuesta GFS incompleta para la grilla solicitada")
            responses.update(canonical(payload).encode())
            for point, cell in zip(sub, payload):
                position = (cell["latitude"], cell["longitude"])
                if not np.allclose(position, point, atol=1e-5, rtol=0):
                    raise ValueError(f"Celda GFS distinta de la solicitada: {point} / {position}")
                returned.append(position)
                if cell.get("utc_offset_seconds") != 0:
                    raise ValueError("El proveedor debe entregar horas UTC")
                hourly = cell["hourly"]
                times = utc_hours(tuple(f"{stamp}:00Z" for stamp in hourly["time"]))
                if verified_times is None:
                    verified_times = times
                if times != verified_times:
                    raise ValueError("Las horas GFS difieren entre celdas o lotes")
                if any(cell["hourly_units"].get(key) != unit for key, unit in HOURLY.items()):
                    raise ValueError("Unidades GFS inesperadas")
                rh, temp, speed, direction = (np.asarray(hourly[key], dtype=float) for key in HOURLY)
                if any(array.shape != (len(times),) for array in (rh, temp, speed, direction)):
                    raise ValueError("Serie GFS desalineada con horas válidas")
                if (not all(np.isfinite(array).all() for array in (rh, temp, speed, direction))
                        or np.any(speed < 0) or np.any((direction < 0) | (direction > 360))):
                    raise ValueError("Valores GFS inválidos o cobertura incompleta")
                radians = np.deg2rad(direction)
                series.append(np.stack((rh, temp + 273.15, -speed * np.sin(radians),
                                        -speed * np.cos(radians)), axis=-1))
        values = np.stack(series, axis=1).reshape(len(verified_times), 17, 13, 4).astype("float32")
        provenance = canonical(dict(snapshot=responses.hexdigest(), endpoint=self.endpoint,
                                    request=self.params, product=self.params["models"],
                                    returned_coordinates=returned, access="compatibility_check",
                                    transforms=["C to K", "meteorological speed/direction to U/V"]))
        return WeatherBlock(values, verified_times, GFS_LATS, GFS_LONS, "Open-Meteo", self.mode,
                            provenance, acquired_at=datetime.now(timezone.utc).isoformat(),
                            warnings=("Ciclo y horizonte no informados por el proveedor",
                                      "Equivalencia con los insumos del reto pendiente"))
