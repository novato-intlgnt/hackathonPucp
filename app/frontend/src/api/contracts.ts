// Candidatos de serialización para el contrato v1. Las rutas propuestas viven en planning.ts.
export type Mode = 'historical' | 'live' | 'demo'
export type Variable = 'RH' | 'T' | 'U' | 'V'
export type LonLat = [lon: number, lat: number]
export type Bbox = [west: number, south: number, east: number, north: number]
export type TimeRange = { from: string; to: string }
export type Availability = 'available' | 'no_coverage' | 'insufficient_context'
export type Fields = { RH: number; T: number; U: number; V: number }
export type Geometry = { type: 'Polygon'; coordinates: LonLat[][] }
  | { type: 'MultiPolygon'; coordinates: LonLat[][][] }
export type Line = { type: 'LineString'; coordinates: LonLat[] }
export type Versioned<T> = { id: string; version: string; name: string; geometry: T }

export type Forecast = {
  forecast_id: string
  mode: Mode
  field_source: 'gfs' | 'ai'
  source: string
  model: string | null
  snapshot_id: string | null
  grid: { id: string; resolution_km: number; bbox?: Bbox }
  issued_at: string | null
  acquired_at: string | null
  hours?: string[]
  valid_from: string
  valid_to: string
  freshness: 'current' | 'stale' | 'historical'
  coverage: Availability
  input_hash: string | null
  unavailable_reason: string | null
  units: { RH: '%'; T: 'K'; U: 'm/s'; V: 'm/s' }
  version: string
  warnings: string[]
}

export type Catalog = { forecasts: Forecast[] }
export type Hour = { valid_at: string } & (
  | { availability: 'available'; values: Fields; reason: null }
  | { availability: Exclude<Availability, 'available'>; values: null; reason: string }
)
export type Point = {
  forecast_id: string
  method: 'nearest_center'
  cell: LonLat | null
  series: Hour[]
}
export type Grid = {
  forecast_id: string
  valid_at: string
  lat: number[]
  lon: number[]
  lat_edges?: number[]
  lon_edges?: number[]
  shape: [rows: number, columns: number]
  mask: boolean[][]
  values: Partial<Record<Variable, (number | null)[][]>>
  reason: string | null
}
export type PlanOption = { route_id: string; route_version: string; valid_at: string }
export type PlanComparison = {
  forecast_id: string
  rules_version: string | null
  alternatives: (PlanOption & {
    coverage: number | null
    evaluation: 'evaluated' | 'unavailable'
    reason: string | null
  })[]
}
