import { queryOptions } from '@tanstack/react-query'
import { request } from '../../api/http'
import type { Geometry, Line, PlanComparison, PlanOption, Versioned } from '../../api/contracts'

// Propuestas para P02. Se ejercitan con MSW y ninguna pantalla las invoca todavía.
export const planningQueries = {
  zones: (domain: string) => queryOptions({
    queryKey: ['planning', 'zones', domain],
    queryFn: ({ signal }) => request<{ zones: Versioned<Geometry>[] }>('/v1/zones', {
      query: { domain }, signal,
    }),
  }),
  routes: (zoneId: string) => queryOptions({
    queryKey: ['planning', 'routes', zoneId],
    queryFn: ({ signal }) => request<{ routes: Versioned<Line>[] }>('/v1/routes', {
      query: { zone_id: zoneId }, signal,
    }),
  }),
  comparison: (forecastId: string, alternatives: PlanOption[]) => queryOptions({
    queryKey: ['planning', 'comparison', forecastId, alternatives],
    queryFn: ({ signal }) => request<PlanComparison>('/v1/plans/compare', {
      body: { forecast_id: forecastId, alternatives }, signal,
    }),
  }),
}
