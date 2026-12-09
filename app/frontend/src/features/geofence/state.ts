import { distance, gapMs, type Position } from '../mobility/position'
import type { Polygon } from '../herds/geometry'
import { boundary, type Side } from './geometry'

export const rules = { version: 1, margin: 5, interval: 5000, observations: 3, dwell: 10_000, gap: gapMs } as const
export type Evidence = Pick<Position, 'id' | 'acquiredAt' | 'accuracy'> & { sessionId?: string }
export type State = {
  confirmed?: Side
  reference?: Side
  recovering?: boolean
  latest?: Position
  candidate?: { side: Side; evidence: Evidence[] }
  status: 'waiting' | Side | 'indeterminate' | 'entryPending' | 'exitPending' | 'signal' | 'interrupted'
}
export type Transition = {
  type: 'entry' | 'exit' | 'gap' | 'signal' | 'recovered' | 'changed'
  before?: Side
  after?: Side
  evidence?: Evidence[]
}
export const initial: State = { status: 'waiting' }

export function interrupt(state: State, status: 'signal' | 'interrupted'): State {
  return { confirmed: state.confirmed, recovering: true, status }
}

export function observe(state: State, polygon: Polygon, point: Position, sessionId?: string): [State, Transition[]] {
  return transition(state, point, () => boundary(point.coordinates, polygon), sessionId)
}

export function transition(state: State, point: Position, measure: () => ReturnType<typeof boundary>, sessionId?: string): [State, Transition[]] {
  const previous = state.latest
  const elapsed = previous ? point.acquiredAt - previous.acquiredAt : Infinity
  if (elapsed <= 0) return [state, []]
  if (point.quality !== 'usable') {
    return [{ ...state, candidate: undefined, status: 'indeterminate' }, []]
  }
  if (elapsed < rules.interval) return [state, []]
  const events: Transition[] = []
  if (previous && (elapsed > rules.gap || distance(previous, point) > elapsed / 1000 * 12 + point.accuracy + previous.accuracy)) {
    events.push({ type: 'gap', before: state.confirmed })
    state = interrupt(state, 'interrupted')
  }
  const metric = measure()
  if (metric.side === 'boundary' || metric.metres <= point.accuracy + rules.margin) {
    return [{ ...state, latest: point, candidate: undefined, status: 'indeterminate' }, events]
  }
  const side = metric.side
  const evidence = { id: point.id, acquiredAt: point.acquiredAt, accuracy: point.accuracy, sessionId }
  if (!state.reference) {
    if (state.recovering) {
      events.push({ type: 'recovered', before: state.confirmed, after: side, evidence: [evidence] })
      if (state.confirmed && state.confirmed !== side) {
        events.push({ type: 'changed', before: state.confirmed, after: side, evidence: [evidence] })
      }
    }
    return [{ reference: side, confirmed: side, latest: point, status: side }, events]
  }
  if (side === state.reference) return [{ ...state, latest: point, candidate: undefined, status: side }, events]
  const samples = [...(state.candidate?.side === side ? state.candidate.evidence : []), evidence]
  if (samples.length >= rules.observations && point.acquiredAt - samples[0].acquiredAt >= rules.dwell) {
    events.push({ type: side === 'inside' ? 'entry' : 'exit', before: state.confirmed, after: side, evidence: samples })
    return [{ reference: side, confirmed: side, latest: point, status: side }, events]
  }
  return [{ ...state, latest: point, candidate: { side, evidence: samples }, status: side === 'inside' ? 'entryPending' : 'exitPending' }, events]
}
