import type { Bbox } from '../../api/contracts'

export type Scope = 'zone' | 'route'
export type Metric = 'temperature_c' | 'relative_humidity_pct' | 'wind_speed_m_s'
export type Statistic = 'min' | 'max' | 'mean'
export type Reference<T extends number | string> = { id: string; version: T }
export type Criterion = { scope: Scope; metric: Metric; statistic: Statistic }
export type Preference = Criterion & { direction: 'minimize' | 'maximize' }
export type Constraint = Criterion & { operator: 'at_most' | 'at_least'; limit: number }
export type Alternative = {
  id: string
  herd: Reference<number>
  zone: Reference<string>
  route?: Reference<string>
  from: string
  to: string
  constraints?: Constraint[]
}
export type PlanRequest = { id: string; snapshot_id: string; alternatives: Alternative[]; preferences?: Preference[] }
export type Snapshot = {
  forecast_id: string
  snapshot_id: string
  mode: 'historical'
  field_source: 'ai'
  source: string
  model: string
  domain: string
  valid_times: string[]
  input_hash: string
  artifact_sha256: string
  manifest_sha256: string
  issued_at: string | null
  acquired_at: string | null
  generated_at: null
  valid_from: string
  valid_to: string
  freshness: 'historical'
  coverage: 'available'
  unavailable_reason: null
  version: string
  warnings: string[]
  units: { RH: '%'; T: 'K'; U: 'm/s'; V: 'm/s' }
  grid: { id: string; resolution_km: number; crs: 'EPSG:4326'; shape: [number, number];
    orientation: 'south_to_north,west_to_east'; topology: 'rectilinear'; bbox: Bbox; cell_bbox: Bbox }
}
export type SupportStatus = 'complete' | 'partial' | 'no_coverage' | 'insufficient_data'
export type Metrics = Record<Metric, Record<Statistic | 'std', number>>
export type TerritoryResult = {
  status: SupportStatus
  footprint_covers_geometry: boolean
  cell_count: number
  cells: [row: number, column: number][]
  valid_pairs: number
  expected_pairs: number
  valid_pair_fraction: number | null
  materialized_hours: string[]
  missing_hours: string[]
  valid_hours: number
  metrics: Metrics | null
  mean_wind_vector: { u_m_s: number; v_m_s: number; speed_m_s: number; direction_from_deg: number | null } | null
  by_hour: { valid_at: string; valid_cells: number; metrics: Metrics | null }[]
}
export type Rule = { id: 'references_current' | 'complete_weather_support'; outcome: 'met' | 'not_evaluable' }
  | { id: 'declared_limit'; outcome: 'met' | 'violated' | 'not_evaluable'; input: Constraint; value: number | null }
export type Result = {
  id: string
  status: SupportStatus | 'constraint_unmet'
  territories: { zone: TerritoryResult; route?: TerritoryResult }
  ticks: string[]
  rules: Rule[]
}
export type Comparison = {
  status: 'descriptive' | 'incomparable' | 'pareto'
  criteria: Preference[]
  values: Record<string, (number | null)[]>
  excluded: Record<string, 'incomplete_or_constraint'>
  frontier: string[]
  dominates: [string, string][]
  selected: string | null
}
export type Evaluation = {
  request: PlanRequest
  snapshot: Snapshot
  algorithm: string
  rules_version: string
  results: Result[]
  comparison: Comparison
}
export type SavedPlan = { id: string; evaluated_at: string; evaluation: Evaluation; snapshot_available: boolean }
