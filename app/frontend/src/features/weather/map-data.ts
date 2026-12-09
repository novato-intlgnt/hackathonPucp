import { message } from '../../i18n/runtime'
import type { Bbox, Forecast, Grid, LonLat, Variable } from '../../api/contracts'
import { ApiError } from '../../api/http'

export const scales = {
  T: { name: 'weather.scale.temperature', unit: '°C', thresholds: [0, 5, 10, 15, 20], colors: ['#38266e', '#355a9c', '#4b94b3', '#e4cc79', '#db813d', '#a43a29'] },
  RH: { name: 'weather.scale.humidity', unit: '%', thresholds: [20, 40, 60, 80], colors: ['#f1e5a2', '#a8cc97', '#5baf9f', '#287c91', '#21466b'] },
  wind: { name: 'weather.scale.wind', unit: 'm/s', thresholds: [2, 5, 8, 12], colors: ['#f0e7d6', '#cab7d8', '#a185b9', '#795398', '#4d2868'] },
} as const
export type WeatherLayer = keyof typeof scales
export const missingColor = '#777b77'
export const worldBounds: Bbox = [-180, -90, 180, 90]
export const gridVariables: Variable[] = ['T', 'RH', 'U', 'V']

export function validateGrid(grid: Grid, id: string, hour: string, bbox: Bbox, variables: Variable[]) {
  const axis = (values: number[], min: number, max: number) => Array.isArray(values)
    && values.every((value, i) => Number.isFinite(value) && value >= min && value <= max
      && (i === 0 || value > values[i - 1]))
  const fail = () => { throw new ApiError('response', message('weather.response.gridValidation')) }
  if (grid.forecast_id !== id || grid.valid_at !== hour || !axis(grid.lon, bbox[0], bbox[2])
    || !axis(grid.lat, bbox[1], bbox[3]) || !Array.isArray(grid.shape) || grid.shape.length !== 2
    || grid.shape[0] !== grid.lat.length || grid.shape[1] !== grid.lon.length) fail()
  const validEdges = (edges: number[] | undefined, centers: number[], limit: number) => edges === undefined
    || (axis(edges, -limit, limit) && edges.length === (centers.length ? centers.length + 1 : 0)
      && centers.every((center, i) => edges[i] < center && center < edges[i + 1]))
  if (!validEdges(grid.lon_edges, grid.lon, 180) || !validEdges(grid.lat_edges, grid.lat, 90)) fail()
  const matrix = <T>(rows: T[][] | undefined, valid: (value: T) => boolean) => Array.isArray(rows)
    && rows.length === grid.lat.length
    && rows.every((row) => Array.isArray(row) && row.length === grid.lon.length && row.every(valid))
  if (!matrix(grid.mask, (value) => typeof value === 'boolean') || !grid.values
    || variables.some((variable) => !matrix(grid.values[variable], (value) => value === null
      || (Number.isFinite(value) && (variable !== 'RH' || (value >= 0 && value <= 100))
        && (variable !== 'T' || value >= 0))))) fail()
  return grid
}

export function cellEdges(axis: number[]) {
  if (axis.length < 2) return []
  return [axis[0] - (axis[1] - axis[0]) / 2,
    ...axis.slice(1).map((center, index) => (axis[index] + center) / 2),
    axis[axis.length - 1] + (axis.at(-1)! - axis.at(-2)!) / 2]
}

export function leafletPosition([lon, lat]: LonLat): [number, number] {
  return [lat, lon]
}

export function centerCoverage(grid: Grid): Bbox | undefined {
  if (!grid.lon.length || !grid.lat.length) return
  return [grid.lon[0], grid.lat[0], grid.lon.at(-1)!, grid.lat.at(-1)!]
}

export function availableFrames(forecasts: Forecast[]) {
  return forecasts
    .filter((forecast) => forecast.coverage === 'available')
    .flatMap((forecast) => (forecast.hours ?? [forecast.valid_from]).map((validAt) => ({ forecast, validAt })))
    .sort((left, right) => Date.parse(left.validAt) - Date.parse(right.validAt))
}

export function layerValue(grid: Grid, layer: WeatherLayer, row: number, col: number) {
  if (!grid.mask[row][col]) return null
  if (layer === 'wind') {
    const u = grid.values.U?.[row][col]
    const v = grid.values.V?.[row][col]
    return u == null || v == null ? null : Math.hypot(u, v)
  }
  const value = grid.values[layer]?.[row][col]
  return value == null ? null : layer === 'T' ? value - 273.15 : value
}

export function layerColor(layer: WeatherLayer, value: number | null) {
  if (value === null) return missingColor
  const { thresholds, colors } = scales[layer]
  return colors[thresholds.filter((threshold) => value >= threshold).length]
}
