import { localTransaction } from '../../app/local-db'
import type { Polygon } from '../herds/geometry'
import type { Side } from './geometry'
import { rules, type Transition } from './state'

export type Pasture = { id: string; name: string; version: string; geometry: Polygon }
type Lifecycle = 'started' | 'stopped' | 'interrupted' | 'revision'
export type Event = (Transition | { type: Lifecycle; before?: Side; after?: Side; evidence?: undefined }) & {
  id: string
  fenceId: string
  pastureId: string
  revision: string
  at: number
  rulesVersion: number
}
export type Fence = {
  slot: 'territory'
  id: string
  pasture: Pasture
  source: 'manual'
  createdAt: number
  changedAt: number
  rules: typeof rules
  status: 'inactive' | 'running' | 'interrupted' | 'revision'
  confirmed?: Side
  events: Event[]
}

export const readFence = (): Promise<Fence | undefined> =>
  localTransaction('geofence', 'readonly', store => store.get('territory'))
export const writeFence = (fence: Fence) => localTransaction('geofence', 'readwrite', store => store.put(fence))
export const deleteFence = () => localTransaction('geofence', 'readwrite', store => store.delete('territory'))

// One bounded record commits the reference and its events together.
export function record(fence: Fence, ...changes: (Transition | { type: Lifecycle; before?: Side })[]): Fence {
  const at = Date.now()
  const events = changes.map(change => ({ ...change, id: crypto.randomUUID(), at,
    fenceId: fence.id, pastureId: fence.pasture.id, revision: fence.pasture.version, rulesVersion: fence.rules.version }))
  return { ...fence, changedAt: at, events: [...fence.events, ...events].slice(-200) }
}
