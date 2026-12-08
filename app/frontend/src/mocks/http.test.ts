import { afterAll, afterEach, beforeAll, describe, expect, it, vi } from 'vitest'
import { QueryClient, QueryObserver } from '@tanstack/react-query'
import { delay, http, HttpResponse } from 'msw'
import { setupServer } from 'msw/node'
import { apiUrl, request } from '../api/http'
import type { Catalog, Grid, Point } from '../api/contracts'
import { pilotDomain, replayWindow, samplePoint, type Scenario } from '../features/weather/fixtures-config'
import { displayMetrics, limaDate } from '../features/weather/presentation'
import { weatherQueries } from '../features/weather/queries'
import { gridVariables, worldBounds } from '../features/weather/map-data'
import { handlersFor } from './handlers'

const origin = 'http://localhost'
const server = setupServer(...handlersFor(origin, 0))

vi.hoisted(() => vi.stubEnv('VITE_ENABLE_MOCKS', 'true'))

beforeAll(() => {
  vi.stubGlobal('window', { location: { origin } })
  server.listen({ onUnhandledRequest: 'error' })
})
afterEach(() => server.resetHandlers())
afterAll(() => {
  server.close()
  vi.unstubAllGlobals()
  vi.unstubAllEnvs()
})

function catalog(fixture: Scenario) {
  const historical = fixture === 'historical'
  return request<Catalog>('/v1/forecasts', {
    query: { domain: pilotDomain, mode: historical ? 'historical' : 'demo', ...(historical ? replayWindow : {}) },
    fixture,
  })
}

async function point(fixture: Scenario) {
  const { forecasts: [forecast] } = await catalog(fixture)
  const data = await request<Point>(`/v1/forecasts/${forecast.forecast_id}/point`, {
    query: { lon: samplePoint[0], lat: samplePoint[1], valid_at: forecast.valid_from }, fixture,
  })
  return { forecast, data }
}

describe('API simulada', () => {
  it('sirve valores físicos coherentes en punto y grilla y los presenta en hora Lima', async () => {
    const { forecast, data } = await point('demo')
    const grid = await request<Grid>(`/v1/forecasts/${forecast.forecast_id}/grid`, {
      query: { bbox: '-78,-10,-77.47,-9.47', valid_at: forecast.valid_from, variables: 'RH,T,U,V' },
    })
    expect(grid.shape).toEqual([2, 2])
    expect(data.cell).toEqual([grid.lon[0], grid.lat[0]])
    expect(data.series[0].values).toEqual({
      RH: grid.values.RH?.[0][0], T: grid.values.T?.[0][0], U: grid.values.U?.[0][0], V: grid.values.V?.[0][0],
    })
    expect(displayMetrics(data.series[0].values!)).toEqual({ temperature: '8.2', humidity: '68', wind: '5' })
    expect(limaDate(forecast.valid_from)).toMatch(/7:00/)
    expect(displayMetrics({ RH: 110, T: 280, U: 0, V: 0 })).toBeNull()
  })

  it('distingue replay y vigencia de demo', async () => {
    expect((await point('historical')).forecast).toMatchObject({
      mode: 'historical', freshness: 'historical', snapshot_id: 'fixture-20240702',
    })
    expect((await point('stale')).forecast).toMatchObject({ mode: 'demo', freshness: 'stale' })
    await expect(request<Catalog>('/v1/forecasts', {
      query: { domain: pilotDomain, mode: 'live' },
    })).resolves.toEqual({ forecasts: [] })
  })

  it.each([
    ['no-coverage', 'no_coverage'],
    ['insufficient-context', 'insufficient_context'],
  ] as const)('explica la ausencia de datos en %s', async (fixture, availability) => {
    const { data } = await point(fixture)
    expect(data.series[0]).toMatchObject({ availability, values: null, reason: expect.any(String) })
  })

  it('distingue error HTTP, red interrumpida y bloque en preparación', async () => {
    await expect(catalog('server-error')).rejects.toMatchObject({ kind: 'http', status: 500, code: 'internal_error' })
    await expect(catalog('interrupted')).rejects.toMatchObject({ kind: 'network' })
    server.use(http.get(apiUrl('/v1/forecasts', origin).href, () => new HttpResponse(null, { status: 202 })))
    await expect(catalog('demo')).rejects.toMatchObject({ kind: 'pending', status: 202 })
  })

  it('propaga la cancelación del consumidor', async () => {
    server.use(http.get(apiUrl('/v1/forecasts', origin).href, async () => {
      await delay(100)
      return HttpResponse.json({ forecasts: [] })
    }))
    const controller = new AbortController()
    const result = request('/v1/forecasts', { signal: controller.signal })
    controller.abort()
    await expect(result).rejects.toMatchObject({ name: 'AbortError' })
  })

  it('cancela la grilla anterior al seleccionar otra hora', async () => {
    const { forecasts } = await catalog('demo')
    const first = forecasts[0]
    const next = forecasts[2]
    const client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 } } })
    const options = (forecast: typeof first) => weatherQueries.grid(forecast.forecast_id, {
      bbox: worldBounds, variables: gridVariables, valid_at: forecast.valid_from,
    }, 'demo')
    let dispatched!: () => void
    let aborted!: () => void
    const started = new Promise<void>((resolve) => { dispatched = resolve })
    const canceled = new Promise<void>((resolve) => { aborted = resolve })
    server.use(http.get(apiUrl('/v1/forecasts/' + first.forecast_id + '/grid', origin).href, async ({ request }) => {
      request.signal.addEventListener('abort', aborted, { once: true })
      dispatched()
      await delay(100)
      return HttpResponse.json({})
    }))
    const observer = new QueryObserver(client, options(first))
    const unsubscribe = observer.subscribe(() => {})
    try {
      await started
      observer.setOptions(options(next))
      await canceled
      await vi.waitFor(() => expect(observer.getCurrentResult().data?.valid_at).toBe(next.valid_from))
      expect(client.getQueryData(options(first).queryKey)).toBeUndefined()
    } finally {
      unsubscribe()
      client.clear()
    }
  })

  it('permite recorrer las consultas propuestas sin evaluar una ruta', async () => {
    const { zones } = await request<{ zones: { id: string }[] }>('/v1/zones', { query: { domain: pilotDomain } })
    const { routes } = await request<{ routes: { id: string; version: string }[] }>('/v1/routes', {
      query: { zone_id: zones[0].id },
    })
    const { forecasts: [forecast] } = await catalog('demo')
    const data = await request<{ alternatives: unknown[] }>('/v1/plans/compare', {
      body: { forecast_id: forecast.forecast_id, alternatives: [{
        route_id: routes[0].id, route_version: routes[0].version, valid_at: forecast.valid_from,
      }] },
    })
    expect(data.alternatives).toEqual([expect.objectContaining({ coverage: null, evaluation: 'unavailable' })])
  })
})
