import type { LonLat, TimeRange } from '../../api/contracts'

export const samplePoint: LonLat = [-77.5, -9.5]
export const pilotDomain = 'cordillera-blanca'
export const replayWindow: TimeRange = {
  from: '2024-07-02T12:00:00Z', to: '2024-07-03T09:00:00Z',
}

export const scenarios = {
  demo: 'scenario.demo',
  historical: 'scenario.historical',
  'no-coverage': 'weather.noCoverage',
  'insufficient-context': 'weather.insufficientContext',
  'server-error': 'scenario.serverError',
  'interrupted': 'weather.interrupted',
  partial: 'scenario.partial',
  pending: 'weather.pending',
  stale: 'weather.stale',
} as const

export type Scenario = keyof typeof scenarios

export function scenarioFrom(value: string | null): Scenario {
  return value && Object.hasOwn(scenarios, value) ? value as Scenario : 'demo'
}
