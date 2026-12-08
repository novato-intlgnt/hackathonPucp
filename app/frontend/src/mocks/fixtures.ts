import type { Fields, Forecast, Grid, Hour, LonLat, Point, Versioned, Geometry, Line } from '../api/contracts'
import { samplePoint, type Scenario } from '../features/weather/fixtures-config'

const validTimes = ['2024-07-02T12:00:00Z', '2024-07-02T18:00:00Z', '2024-07-03T02:00:00Z', '2024-07-03T08:00:00Z']
const fields = { RH: 68, T: 281.35, U: 3, V: 4 }
const gridLon = Array.from({ length: 35 }, (_, col) => Number((samplePoint[0] + 0.0275 * col).toFixed(6)))
const gridLat = Array.from({ length: 70 }, (_, row) => Number((samplePoint[1] + 0.027 * row).toFixed(6)))

export function forecastFor(scenario: Scenario, frame = 0): Forecast {
  const historical = scenario === 'historical'
  return {
    forecast_id: (historical ? 'fixture-replay-20240702' : 'fixture-demo-20240702') + (frame ? '-' + frame : ''),
    mode: historical ? 'historical' : 'demo',
    field_source: 'ai',
    source: historical ? 'Muestra de replay histórico' : 'Demostración sintética',
    model: historical ? 'M03@1 (referencia simulada)' : 'Modelo de ejemplo',
    snapshot_id: historical ? 'fixture-20240702' : null,
    grid: { id: 'fixture-wrf-3km', resolution_km: 3 },
    issued_at: null,
    acquired_at: '2024-07-02T18:30:00Z',
    valid_from: validTimes[frame],
    valid_to: validTimes[frame],
    freshness: historical ? 'historical' : scenario === 'stale' ? 'stale' : 'current',
    coverage: scenario === 'no-coverage' ? 'no_coverage'
      : scenario === 'insufficient-context' || frame === 1 ? 'insufficient_context' : 'available',
    unavailable_reason: scenario === 'no-coverage' ? 'El punto está fuera de la zona cubierta.'
      : scenario === 'insufficient-context' || frame === 1 ? 'Faltan horas previas para obtener el pronóstico.' : null,
    input_hash: null,
    units: { RH: '%', T: 'K', U: 'm/s', V: 'm/s' },
    version: 'fixture-v1',
    warnings: scenario === 'stale' ? ['Actualiza el pronóstico antes de usarlo para planificar.'] : [],
  }
}

export function forecastsFor(scenario: Scenario) {
  return validTimes.map((_, frame) => forecastFor(scenario, frame))
}

function coveredCell(forecast: Forecast, scenario: Scenario, row: number, column: number) {
  return forecast.coverage === 'available' && (scenario !== 'partial' || row < 50 + column / 3)
}

function cellValues(forecast: Forecast, scenario: Scenario, row: number, column: number): Fields | null {
  if (!coveredCell(forecast, scenario, row, column)
    || (scenario === 'partial' && row >= 12 && row <= 21 && column >= 17 && column <= 25)) return null
  const frame = validTimes.indexOf(forecast.valid_from)
  const band = Math.sin((column + row) / 12) * Math.sin(row / 11)
  return {
    RH: fields.RH - row * 0.55 + column * 0.45 + frame * 2,
    T: fields.T + column * 0.44 - row * 0.21 + 4 * band + frame * 1.5,
    U: fields.U + column * 0.23 - row * 0.13,
    V: fields.V + row * 0.1 + frame,
  }
}

function nearest(axis: number[], coordinate: number) {
  return axis.reduce((best, center, i) =>
    Math.abs(center - coordinate) < Math.abs(axis[best] - coordinate) ? i : best, 0)
}

export function pointFor(forecast: Forecast, coordinates: LonLat, valid_at: string, scenario: Scenario): Point {
  const [lon, lat] = coordinates
  const inside = lon >= gridLon[0] && lon <= gridLon.at(-1)! && lat >= gridLat[0] && lat <= gridLat.at(-1)!
  const column = nearest(gridLon, lon)
  const row = nearest(gridLat, lat)
  const values = inside ? cellValues(forecast, scenario, row, column) : null
  const availability = !inside || (forecast.coverage !== 'insufficient_context'
    && !coveredCell(forecast, scenario, row, column)) ? 'no_coverage' : 'insufficient_context'
  const hour: Hour = values
    ? { valid_at, availability: 'available', values, reason: null }
    : { valid_at, availability, values: null, reason: !inside ? 'El punto está fuera de la zona cubierta.'
      : forecast.unavailable_reason ?? 'La celda no tiene datos para esta hora.' }
  return {
    forecast_id: forecast.forecast_id, method: 'nearest_center',
    cell: inside && forecast.coverage !== 'no_coverage' ? [gridLon[column], gridLat[row]] : null,
    series: [hour],
  }
}

export function gridFor(forecast: Forecast, bbox: number[], variables: string[], scenario: Scenario): Grid {
  const [west, south, east, north] = bbox
  const rows = gridLat.map((_, i) => i).filter((i) => gridLat[i] >= south && gridLat[i] <= north)
  const cols = gridLon.map((_, i) => i).filter((i) => gridLon[i] >= west && gridLon[i] <= east)
  const mask = rows.map((row) => cols.map((col) => coveredCell(forecast, scenario, row, col)))
  const cells = rows.map((row) => cols.map((col) => cellValues(forecast, scenario, row, col)))
  const values: Grid['values'] = {}
  for (const variable of ['RH', 'T', 'U', 'V'] as const) {
    if (variables.includes(variable)) values[variable] = cells.map((row) => row.map((cell) => cell?.[variable] ?? null))
  }
  return {
    forecast_id: forecast.forecast_id, valid_at: forecast.valid_from,
    lat: rows.map((i) => gridLat[i]), lon: cols.map((i) => gridLon[i]),
    shape: [rows.length, cols.length], values, mask,
    reason: forecast.unavailable_reason ?? (rows.length && cols.length ? null : 'La grilla no cubre este recorte.'),
  }
}

const corner: LonLat = [gridLon[1], gridLat[1]]
export const zones: Versioned<Geometry>[] = [{
  id: 'example-zone', version: '1', name: 'Zona de demostración',
  geometry: { type: 'Polygon', coordinates: [[samplePoint, [corner[0], samplePoint[1]],
    corner, [samplePoint[0], corner[1]], samplePoint]] },
}]
export const routes: Versioned<Line>[] = [{
  id: 'example-route', version: '1', name: 'Recorrido de demostración',
  geometry: { type: 'LineString', coordinates: [samplePoint, corner] },
}]
