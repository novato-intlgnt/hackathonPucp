import type { LonLat, TimeRange } from '../../api/contracts'

export const samplePoint: LonLat = [-77.5, -9.5]
export const pilotDomain = 'cordillera-blanca'
export const replayWindow: TimeRange = {
  from: '2024-07-02T12:00:00Z', to: '2024-07-03T09:00:00Z',
}

export const scenarios = {
  demo: 'Demostración sintética',
  historical: 'Replay histórico simulado',
  'no-coverage': 'Sin cobertura',
  'insufficient-context': 'Contexto temporal insuficiente',
  'server-error': 'Error de servidor',
  'interrupted': 'Conexión interrumpida',
  partial: 'Cobertura parcial y celdas nulas',
  pending: 'Pronóstico en preparación',
  stale: 'Pronóstico desactualizado',
} as const

export type Scenario = keyof typeof scenarios

export function scenarioFrom(value: string | null): Scenario {
  return value && Object.hasOwn(scenarios, value) ? value as Scenario : 'demo'
}
