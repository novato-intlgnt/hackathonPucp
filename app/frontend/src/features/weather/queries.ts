import { queryOptions, useQuery } from '@tanstack/react-query'
import { ApiError, mocksEnabled, request } from '../../api/http'
import type { Bbox, Catalog, Grid, LonLat, Mode, Point, TimeRange, Variable } from '../../api/contracts'

import { useSearchParams } from 'react-router'
import { pilotDomain, replayWindow, scenarioFrom } from './fixtures-config'
import { validateGrid } from './map-data'

type CatalogParams = { mode: Mode; domain: string } & Partial<TimeRange>
type PointParams = { coordinates: LonLat } & ({ valid_at: string } | TimeRange)
type GridParams = { bbox: Bbox; valid_at: string; variables: Variable[] }

export const weatherQueries = {
  catalog: (params: CatalogParams, fixture?: string) => queryOptions({
    queryKey: ['weather', 'catalog', params, fixture],
    queryFn: async ({ signal }) => {
      const catalog = await request<Catalog>('/v1/forecasts', { query: params, signal, fixture })
      if (!Array.isArray(catalog.forecasts) || catalog.forecasts.some(
        (forecast) => !forecast || typeof forecast.forecast_id !== 'string' || !forecast.forecast_id
          || forecast.mode !== params.mode || typeof forecast.source !== 'string'
          || (forecast.model !== null && typeof forecast.model !== 'string')
          || typeof forecast.valid_from !== 'string' || !Number.isFinite(Date.parse(forecast.valid_from))
          || (forecast.hours !== undefined && (!Array.isArray(forecast.hours) || !forecast.hours.length
            || forecast.hours.some((hour, index) => typeof hour !== 'string' || !Number.isFinite(Date.parse(hour))
              || (index > 0 && hour <= forecast.hours![index - 1]))))
          || (forecast.grid?.bbox !== undefined && (!Array.isArray(forecast.grid.bbox)
            || forecast.grid.bbox.length !== 4 || forecast.grid.bbox.some((value, index) =>
              !Number.isFinite(value) || Math.abs(value) > (index % 2 ? 90 : 180))
            || forecast.grid.bbox[0] > forecast.grid.bbox[2] || forecast.grid.bbox[1] > forecast.grid.bbox[3]))
          || forecast.units?.T !== 'K' || forecast.units?.RH !== '%'
          || forecast.units?.U !== 'm/s' || forecast.units?.V !== 'm/s'
          || !Array.isArray(forecast.warnings) || forecast.warnings.some((warning) => typeof warning !== 'string'),
      )) {
        throw new ApiError('response', 'El catálogo meteorológico no coincide con el modo solicitado.')
      }
      return catalog
    },
  }),
  point: (id: string, { coordinates: [lon, lat], ...time }: PointParams, fixture?: string) => queryOptions({
    enabled: Boolean(id),
    queryKey: ['weather', id, 'point', lon, lat, time, fixture],
    queryFn: async ({ signal }) => {
      const point = await request<Point>(`/v1/forecasts/${encodeURIComponent(id)}/point`, {
        query: { lon, lat, ...time }, signal, fixture,
      })
      if (point.forecast_id !== id || !Array.isArray(point.series)) {
        throw new ApiError('response', 'La consulta por punto no coincide con el bloque solicitado.')
      }
      return point
    },
  }),
  grid: (id: string, { bbox, variables, ...time }: GridParams, fixture?: string) => queryOptions({
    queryKey: ['weather', id, 'grid', bbox, time, variables, fixture],
    queryFn: async ({ signal }) => {
      const grid = await request<Grid>(`/v1/forecasts/${encodeURIComponent(id)}/grid`, {
        query: { bbox: bbox.join(','), variables: variables.join(','), ...time }, signal, fixture,
      })
      return validateGrid(grid, id, time.valid_at, bbox, variables)
    },
  }),
}

export function useWeatherCatalog() {
  const [params] = useSearchParams()
  const fixture = mocksEnabled ? scenarioFrom(params.get('escenario')) : undefined
  const mode = fixture === 'historical' || (!fixture && import.meta.env.VITE_WEATHER_MODE === 'historical')
    ? 'historical' : fixture ? 'demo' : 'live'
  const catalog = useQuery(weatherQueries.catalog({
    mode, domain: pilotDomain, ...(fixture === 'historical' ? replayWindow : {}),
  }, fixture))
  return { catalog, fixture, mode }
}
