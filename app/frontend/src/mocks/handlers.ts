import { delay, http, HttpResponse } from 'msw'
import { apiUrl } from '../api/http'
import type { PlanComparison, PlanOption } from '../api/contracts'
import { pilotDomain, scenarioFrom } from '../features/weather/fixtures-config'
import { forecastsFor, gridFor, pointFor, routes, zones } from './fixtures'

function problem(status: number, code: string, detail: string) {
  return HttpResponse.json({ code, detail }, { status })
}

function requestScenario(request: Request) {
  return scenarioFrom(request.headers.get('X-Pastoreo-Fixture'))
}

export function handlersFor(origin: string, latency = 350) {
  const path = (suffix: string) => decodeURI(apiUrl(suffix, origin).href)
  return [
    http.get(path('/v1/forecasts'), async ({ request }) => {
      await delay(latency)
      const scenario = requestScenario(request)
      if (scenario === 'server-error') return problem(500, 'internal_error', 'El servicio meteorológico tuvo un problema.')
      if (scenario === 'interrupted') return HttpResponse.error()
      const params = new URL(request.url).searchParams
      if (scenario === 'pending') return new HttpResponse(null, { status: 202 })
      const from = params.get('from')
      const to = params.get('to')
      const forecasts = forecastsFor(scenario).filter((forecast) =>
        params.get('mode') === forecast.mode && params.get('domain') === pilotDomain
        && (!from || from <= forecast.valid_to) && (!to || to >= forecast.valid_from))
      return HttpResponse.json({ forecasts })
    }),
    http.get(path('/v1/forecasts/:id/point'), async ({ request, params }) => {
      await delay(latency)
      const scenario = requestScenario(request)
      const forecast = forecastsFor(scenario).find((block) => block.forecast_id === params.id)
      if (!forecast) return problem(404, 'unknown_forecast', 'El bloque indicado no existe.')
      const query = new URL(request.url).searchParams
      const lon = Number(query.get('lon') ?? NaN)
      const lat = Number(query.get('lat') ?? NaN)
      const validAt = query.get('valid_at')
      const from = query.get('from')
      const to = query.get('to')
      if (!Number.isFinite(lon) || Math.abs(lon) > 180 || !Number.isFinite(lat) || Math.abs(lat) > 90
        || (!validAt && (!from || !to || from > to))) {
        return problem(422, 'invalid_point', 'Revisa las coordenadas y la hora.')
      }
      const hour = forecast.valid_from
      if (validAt ? validAt !== hour : !from || !to || from > hour || to < hour) {
        return HttpResponse.json({ forecast_id: forecast.forecast_id, method: 'nearest_center', cell: null, series: [] })
      }
      return HttpResponse.json(pointFor(forecast, [lon, lat], hour, scenario))
    }),
    http.get(path('/v1/forecasts/:id/grid'), async ({ request, params }) => {
      await delay(latency)
      const scenario = requestScenario(request)
      const forecast = forecastsFor(scenario).find((block) => block.forecast_id === params.id)
      if (!forecast) return problem(404, 'unknown_forecast', 'El bloque indicado no existe.')
      const query = new URL(request.url).searchParams
      const bbox = query.get('bbox')?.split(',').map(Number) ?? []
      const variables = query.get('variables')?.split(',') ?? []
      if (bbox.length !== 4 || !bbox.every(Number.isFinite) || bbox[0] > bbox[2] || bbox[1] > bbox[3]
        || query.get('valid_at') !== forecast.valid_from || !variables.length
        || variables.some((variable) => !['RH', 'T', 'U', 'V'].includes(variable))) {
        return problem(422, 'invalid_grid', 'Revisa el recorte, la hora y las variables.')
      }
      return HttpResponse.json(gridFor(forecast, bbox, variables, scenario))
    }),
    http.get(path('/v1/zones'), ({ request }) => HttpResponse.json({
      zones: new URL(request.url).searchParams.get('domain') === pilotDomain ? zones : [],
    })),
    http.get(path('/v1/routes'), ({ request }) => HttpResponse.json({
      routes: new URL(request.url).searchParams.get('zone_id') === zones[0].id ? routes : [],
    })),
    http.post(path('/v1/plans/compare'), async ({ request }) => {
      const body = await request.json() as { forecast_id?: string; alternatives?: PlanOption[] } | null
      if (typeof body?.forecast_id !== 'string' || !Array.isArray(body.alternatives)) {
        return problem(422, 'invalid_comparison', 'Revisa las alternativas y el bloque.')
      }
      const comparison: PlanComparison = {
        forecast_id: body.forecast_id, rules_version: null,
        alternatives: body.alternatives.map((option) => ({
          ...option, coverage: null, evaluation: 'unavailable', reason: 'Reglas de planificación pendientes.',
        })),
      }
      return HttpResponse.json(comparison)
    }),
  ]
}
