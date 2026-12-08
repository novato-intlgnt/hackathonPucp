import { delay, http, HttpResponse } from 'msw'
import { apiUrl, domainUrl } from '../api/http'
import type { Evaluation, Metric, Metrics, PlanRequest, Result, SavedPlan, Snapshot, TerritoryResult } from '../features/planning/contracts'
import { uuidV4, type Herd } from '../features/herds/domain'
import { demoHerds } from './herds'
import { windowTicks } from '../features/planning/draft'
import type { Territory } from '../features/planning/references'

const hash = 'f'.repeat(64)
const times = ['2024-07-30T21:00:00Z', '2024-07-31T03:00:00Z', '2024-07-31T06:00:00Z', '2024-07-31T09:00:00Z']
const snapshot: Snapshot = {
  forecast_id: hash, artifact_sha256: hash, snapshot_id: 'gfs-fixture', domain: 'cordillera-blanca',
  valid_times: times, mode: 'historical', field_source: 'ai', source: 'Demostración sintética', model: 'M03@1',
  input_hash: 'e'.repeat(64), manifest_sha256: 'd'.repeat(64), issued_at: null, acquired_at: null, generated_at: null,
  valid_from: times[0], valid_to: times.at(-1)!, freshness: 'historical', coverage: 'available', unavailable_reason: null,
  version: '1', warnings: [], units: { RH: '%', T: 'K', U: 'm/s', V: 'm/s' },
  grid: { id: 'fixture', resolution_km: 3, crs: 'EPSG:4326', shape: [2, 2], orientation: 'south_to_north,west_to_east',
    topology: 'rectilinear', bbox: [-77.5, -9.5, -77.473, -9.473], cell_bbox: [-77.5135, -9.5135, -77.4595, -9.4595] },
}
const zone: Territory = { id: '44444444-4444-4444-8444-444444444444', version: '9007199254740993', name: 'Pastura de la ladera', archived_at: null,
  geometry: { type: 'Polygon', coordinates: [[[-77.50,-9.50],[-77.47,-9.50],[-77.47,-9.48],[-77.50,-9.48],[-77.50,-9.50]]] } }
const route: Territory = { id: '55555555-5555-4555-8555-555555555555', version: '1', name: 'Camino a la ladera', archived_at: null, zone_id: zone.id,
  geometry: { type: 'LineString', coordinates: [[-77.50,-9.50],[-77.475,-9.48]] } }
const problem = (status: number, code: string) => HttpResponse.json({ code, detail: code }, { status })
const stats = (value: number) => ({ mean: value, min: value, max: value, std: 0 })

function outcome(body: PlanRequest, scenario: string): Evaluation {
  const results: Result[] = body.alternatives.map((option, index) => {
    const ticks = windowTicks(option.from, option.to)
    const materialized = ticks.filter((tick) => times.includes(tick))
    const cells: TerritoryResult['cells'] = scenario === 'no_coverage' ? [] : [[0, 0], [1, 1]]
    const count = scenario === 'insufficient_data' ? 0 : cells.length
    const samples: Metrics = { temperature_c: stats(8 + index), relative_humidity_pct: stats(65 - index), wind_speed_m_s: stats(5) }
    const support: TerritoryResult = {
      status: !cells.length ? 'no_coverage' : !count || !materialized.length ? 'insufficient_data'
        : scenario === 'partial' || materialized.length !== ticks.length ? 'partial' : 'complete',
      footprint_covers_geometry: cells.length > 0 && scenario !== 'partial', cell_count: cells.length, cells,
      valid_pairs: count * materialized.length, expected_pairs: cells.length * ticks.length,
      valid_pair_fraction: cells.length ? count * materialized.length / (cells.length * ticks.length) : null,
      materialized_hours: materialized, missing_hours: ticks.filter((tick) => !times.includes(tick)),
      valid_hours: count ? materialized.length : 0, metrics: count && materialized.length ? samples : null,
      mean_wind_vector: count && materialized.length ? { u_m_s: 3, v_m_s: 4, speed_m_s: 5, direction_from_deg: 216.87 } : null,
      by_hour: materialized.map((valid_at) => ({ valid_at, valid_cells: count, metrics: count ? samples : null })),
    }
    const violated = scenario === 'constraint_unmet' && support.status === 'complete' && !!option.constraints?.length
    return { id: option.id, status: violated ? 'constraint_unmet' : support.status, ticks,
      territories: { zone: support, ...(option.route ? { route: support } : {}) },
      rules: [{ id: 'references_current', outcome: 'met' }, { id: 'complete_weather_support', outcome: support.status === 'complete' ? 'met' : 'not_evaluable' },
        ...(option.constraints ?? []).map((input, i) => ({ id: 'declared_limit' as const, input,
          outcome: support.status !== 'complete' || (input.scope === 'route' && !option.route) ? 'not_evaluable' as const
            : violated && i === 0 ? 'violated' as const : 'met' as const,
          value: support.status === 'complete' && (input.scope === 'zone' || option.route) ? samples[input.metric][input.statistic] : null }))] }
  })
  const criteria = body.preferences ?? []
  const excluded: Evaluation['comparison']['excluded'] = Object.fromEntries(results.filter((item) => item.status !== 'complete'
    || item.rules.some((rule) => rule.outcome !== 'met')
    || criteria.some((criterion) => !item.territories[criterion.scope])).map(({ id }) => [id, 'incomplete_or_constraint']))
  const eligible = results.filter((item) => !excluded[item.id]).map(({ id }) => id)
  const comparable = criteria.length > 0 && eligible.length >= 2
  const selected = comparable && scenario === 'selected' && !Object.keys(excluded).length ? eligible[0] : null
  return { request: body, algorithm: 'p03@1', rules_version: 'p03-rules@1', snapshot, results, comparison: {
    status: comparable && scenario === 'incomparable' ? 'incomparable' : comparable ? 'pareto' : 'descriptive',
    criteria, excluded, selected,
    frontier: selected ? [selected] : comparable && scenario !== 'incomparable' ? eligible : [],
    dominates: selected ? eligible.slice(1).map((id) => [selected, id]) : [],
    values: Object.fromEntries(results.map((item) => [item.id, criteria.map(({ scope, metric, statistic }) =>
      item.territories[scope]?.status === 'complete' ? item.territories[scope]?.metrics?.[metric as Metric][statistic] ?? null : null)])),
  } }
}

export function planningHandlers(origin: string, herds: ReadonlyMap<string, Herd> = new Map(demoHerds.map((herd) => [herd.id, herd]))) {
  const domain = (suffix: string) => domainUrl('/v1/' + suffix, origin).href
  const weather = (suffix: string) => apiUrl('/v1/' + suffix, origin).href
  const plans = new Map<string, SavedPlan>()
  const scenario = (request: Request) => request.headers.get('X-Pastoreo-Fixture') ?? ''
  const mutation = (save: boolean) => async ({ request }: { request: Request }) => {
    await delay(250)
    const current = scenario(request)
    if (current === 'interrupted') return HttpResponse.error()
    if (['snapshot_unavailable', 'evaluation_timeout', 'topology_unavailable'].includes(current)) return problem(503, current)
    if (current === 'revision_conflict') return problem(409, current)
    const body = await request.json() as PlanRequest
    if (!body || body.snapshot_id !== hash || !Array.isArray(body.alternatives) || !body.alternatives.length
      || body.alternatives.length > (save ? 1 : 8)) return problem(422, 'invalid_input')
    if (!save) return HttpResponse.json(outcome(body, current))
    const previous = plans.get(body.id)
    if (previous) return JSON.stringify(previous.evaluation.request) === JSON.stringify(body)
      ? HttpResponse.json(previous) : problem(409, 'id_conflict')
    const plan = { id: body.id, evaluated_at: '2026-12-08T15:00:00Z', evaluation: outcome(body, current), snapshot_available: current !== 'stored_without_snapshot' }
    plans.set(body.id, plan)
    if (current === 'save_interrupted') return HttpResponse.error()
    return HttpResponse.json(plan, { status: 201, headers: { Location: '/domain-api/v1/plans/' + plan.id } })
  }
  return [
    http.get(weather('forecasts'), ({ request }) => scenario(request) === 'planning'
      ? HttpResponse.json({ forecasts: [{ ...snapshot, hours: times }] }) : undefined),
    http.get(weather('forecasts/' + hash + '/grid'), ({ request }) => HttpResponse.json({
      forecast_id: hash, valid_at: new URL(request.url).searchParams.get('valid_at'),
      lat: [-9.5, -9.473], lon: [-77.5, -77.473], lat_edges: [-9.5135,-9.4865,-9.4595], lon_edges: [-77.5135,-77.4865,-77.4595],
      shape: [2, 2], mask: [[true, false], [true, true]], values: { T: [[281, null], [282, 283]] }, reason: null,
    })),
    http.get(domain('zones'), () => HttpResponse.json({ zones: [zone], next_cursor: null })),
    http.get(domain('routes'), () => HttpResponse.json({ routes: [route], next_cursor: null })),
    http.get(domain('zones/:id'), ({ params }) => params.id === zone.id ? HttpResponse.json(zone) : problem(404, 'not_found')),
    http.get(domain('routes/:id'), ({ params }) => params.id === route.id ? HttpResponse.json(route) : problem(404, 'not_found')),
    http.post(domain('plans/compare'), mutation(false)),
    http.post(domain('plans'), mutation(true)),
    http.get(domain('plans'), ({ request }) => {
      if (scenario(request) === 'interrupted') return HttpResponse.error()
      const query = new URL(request.url).searchParams
      const herd = query.get('herd_id') ?? ''
      const after = query.get('after')
      const limit = query.get('limit') ?? '50'
      if (!uuidV4.test(herd) || (after !== null && !uuidV4.test(after)) || !/^([1-9][0-9]?|100)$/.test(limit)
        || [...query].some(([key]) => !['herd_id', 'after', 'limit'].includes(key) || query.getAll(key).length !== 1)) {
        return problem(422, 'invalid_input')
      }
      if (!herds.has(herd)) return problem(404, 'not_found')
      const matches = [...plans.values()].filter((plan) => plan.evaluation.request.alternatives[0].herd.id === herd)
        .sort((a, b) => b.evaluated_at.localeCompare(a.evaluated_at) || b.id.localeCompare(a.id))
      const boundary = after === null ? -1 : matches.findIndex((plan) => plan.id === after)
      if (after && boundary === -1) return problem(422, 'invalid_input')
      const end = boundary + 1 + Number(limit)
      const summaries = matches.slice(boundary + 1, end).map(({ id, evaluated_at, evaluation, snapshot_available }) => {
        const option = evaluation.request.alternatives[0]
        return { id, evaluated_at, snapshot_available, herd_id: herd, zone_id: option.zone.id, from: option.from, to: option.to,
          forecast_id: evaluation.snapshot.forecast_id, status: evaluation.results[0].status }
      })
      return HttpResponse.json({ plans: summaries, next_cursor: matches.length > end ? summaries.at(-1)?.id : null },
        { headers: { 'Cache-Control': 'no-store' } })
    }),
    http.get(domain('plans/:id'), ({ params }) => {
      const plan = typeof params.id === 'string' ? plans.get(params.id) : undefined
      return plan ? HttpResponse.json(plan) : problem(404, 'not_found')
    }),
  ]
}
