import { QueryClient } from '@tanstack/react-query'
import { expect, it, vi } from 'vitest'
import { weatherQueries } from './queries'
import { availableFrames, gridVariables } from './map-data'
import { pilotDomain } from './fixtures-config'

const base = import.meta.env.VITE_PASTOREO_TEST_API

it.skipIf(!base)('consume el replay privado por HTTP con el cliente F02', async () => {
  vi.stubEnv('VITE_API_BASE_URL', base!)
  vi.stubGlobal('window', { location: { origin: 'http://127.0.0.1:5173' } })
  const client = new QueryClient()
  try {
    const catalog = await client.fetchQuery(weatherQueries.catalog({ domain: pilotDomain, mode: 'historical' }))
    const frames = availableFrames(catalog.forecasts)
    expect(frames).toHaveLength(264)
    const { forecast, validAt } = frames[1]
    expect(forecast.model).toBe('M03@1')
    expect(forecast.freshness).toBe('historical')
    const grid = await client.fetchQuery(weatherQueries.grid(forecast.forecast_id, {
      bbox: forecast.grid.bbox!, valid_at: validAt, variables: gridVariables,
    }))
    expect(grid.shape).toEqual([70, 35])
    const [row, col] = [35, 17]
    const point = await client.fetchQuery(weatherQueries.point(forecast.forecast_id, {
      coordinates: [grid.lon[col], grid.lat[row]], valid_at: validAt,
    }))
    expect(point.series[0].values).toEqual(
      Object.fromEntries(gridVariables.map(variable => [variable, grid.values[variable]![row][col]])),
    )
    await expect(client.fetchQuery(weatherQueries.catalog({ domain: pilotDomain, mode: 'live' })))
      .rejects.toMatchObject({ status: 503, code: 'source_unavailable' })
  } finally {
    client.clear()
    vi.unstubAllGlobals()
    vi.unstubAllEnvs()
  }
})
