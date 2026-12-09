import { ApiError, domainUrl, mocksEnabled, request } from '../../api/http'
import type { Position } from '../mobility/position'
import { subscribePosition } from '../mobility/acquisition'
import { validPolygon } from './geometry'
import { initial, interrupt, observe, rules, type State } from './state'
import { deleteFence, readFence, record, writeFence, type Fence, type Pasture } from './storage'

type View = { fence?: Fence; eventPoint?: Position; state: State; owner: boolean; busy: boolean; notice: string }
let view: View = { state: initial, owner: false, busy: false, notice: '' }
const listeners = new Set<() => void>()
const lockName = 'pastoreo-geofence-' + (mocksEnabled ? 'demo' : 'real')
const channel = typeof BroadcastChannel === 'function' ? new BroadcastChannel(lockName) : undefined
let end: ((reason: 'stopped' | 'interrupted' | 'revision') => void) | undefined
let generation = 0

export const snapshot = () => view
export function subscribe(listener: () => void) {
  listeners.add(listener)
  return () => { listeners.delete(listener) }
}
function publish(change: Partial<View>) {
  generation++
  view = { ...view, ...change }
  for (const listener of listeners) listener()
}
function failure(error: unknown) {
  publish({ notice: error instanceof DOMException && error.name === 'QuotaExceededError'
    ? 'Falta espacio. Se conservan la copia y los eventos guardados.'
    : error instanceof Error ? error.message : 'No se pudo acceder a la supervisión local.' })
}
async function save(fence: Fence) {
  await writeFence(fence)
  publish({ fence })
  channel?.postMessage(null)
  return fence
}
async function recover(fence: Fence | undefined) {
  if (fence?.status !== 'running') return fence
  const next = record({ ...fence, status: 'interrupted' }, { type: 'interrupted', before: fence.confirmed })
  await save(next)
  return next
}

async function exclusive(action: () => Promise<void>) {
  if (view.busy || view.owner) return
  if (!navigator.locks) {
    publish({ notice: 'Este navegador no permite coordinar la supervisión entre pestañas.' })
    return
  }
  publish({ busy: true, notice: '' })
  try {
    await navigator.locks.request(lockName, { ifAvailable: true }, async lock => {
      if (!lock) throw new Error('La supervisión está abierta en otra pestaña.')
      await action()
    })
  } catch (error) { failure(error) }
  finally { publish({ busy: false, owner: false }) }
}

export async function loadFence() {
  if (view.busy || view.owner) return
  const before = generation
  try {
    const fence = await readFence()
    if (before !== generation) return
    publish({ fence })
    if (fence?.status === 'running' && navigator.locks) {
      await navigator.locks.request(lockName, { ifAvailable: true }, async lock => {
        if (lock && !view.busy && !view.owner) publish({ fence: await recover(await readFence()) })
      })
    }
  } catch (error) { failure(error) }
}
if (channel) channel.onmessage = () => { void loadFence() }

export function prepare(pasture: Pasture) {
  return exclusive(async () => {
    const existing = await recover(await readFence())
    if (existing) throw new Error('Elimina la copia local anterior antes de preparar otro límite.')
    if (!validPolygon(pasture.geometry)) throw new Error('El límite de la pastura es inválido.')
    const now = Date.now()
    await save({ slot: 'territory', id: crypto.randomUUID(), pasture: structuredClone(pasture), source: 'manual',
      createdAt: now, changedAt: now, rules, status: 'inactive', events: [] })
  })
}

export function removeFence() {
  return exclusive(async () => {
    await deleteFence()
    publish({ fence: undefined, state: initial })
    channel?.postMessage(null)
  })
}

async function incompatible(fence: Fence, signal: AbortSignal) {
  if (mocksEnabled || !navigator.onLine) return false
  try {
    const current = await request<{ version: string; archived_at: string | null }>(
      '/v1/zones/' + fence.pasture.id, { urlFor: domainUrl, signal })
    return current.archived_at !== null || current.version !== fence.pasture.version
  } catch (error) { return error instanceof ApiError && error.status === 404 }
}

export function checkFence(version: string, archived: boolean, id: string) {
  if (view.fence?.pasture.id !== id || view.fence.status === 'revision'
    || (!archived && version === view.fence.pasture.version)) return
  if (end) { end('revision'); return }
  return exclusive(async () => {
    const fence = await recover(await readFence())
    if (fence?.pasture.id === id && fence.status !== 'revision' && (archived || fence.pasture.version !== version)) {
      await save(record({ ...fence, status: 'revision' }, { type: 'revision', before: fence.confirmed }))
    }
  })
}

export async function verifySavedFence() {
  const fence = view.fence
  if (!fence || view.owner || fence.status === 'revision') return
  if (await incompatible(fence, AbortSignal.timeout(8000)) && view.fence?.id === fence.id) {
    await checkFence(fence.pasture.version, true, fence.pasture.id)
  }
}

export const stopFence = () => end?.('stopped')

export function startFence() {
  return exclusive(async () => {
    if (!isSecureContext || !navigator.geolocation || document.hidden) throw new Error('Abre esta pantalla en HTTPS o localhost con GPS disponible.')
    const current = await recover(await readFence())
    if (!current || !validPolygon(current.pasture.geometry) || current.rules.version !== rules.version
      || current.status === 'revision') throw new Error('Prepara una copia compatible antes de iniciar.')
    let fence: Fence = current
    let state: State = { ...initial, confirmed: current.status === 'interrupted' ? current.confirmed : undefined,
      recovering: current.status === 'interrupted', status: current.status === 'interrupted' ? 'interrupted' : 'waiting' }
    let queue = Promise.resolve()
    let until!: (reason: 'stopped' | 'interrupted' | 'revision') => void
    let reason: 'stopped' | 'interrupted' | 'revision' | undefined
    let timer: number | undefined
    let unsubscribe: (() => void) | undefined
    let lastTimestamp = 0
    const controller = new AbortController()
    const ended = new Promise<'stopped' | 'interrupted' | 'revision'>(resolve => { until = resolve })
    const finish = (next: NonNullable<typeof reason>) => {
      if (reason) return
      reason = next
      window.clearTimeout(timer)
      unsubscribe?.()
      controller.abort()
      until(next)
    }
    const enqueue = (work: () => Promise<void>) => {
      if (reason) return
      queue = queue.then(work).catch(error => { failure(error); finish('interrupted') })
    }
    const signalLost = () => enqueue(async () => {
      if (state.status === 'signal') return
      state = interrupt(state, 'signal')
      fence = await save(record(fence, { type: 'signal', before: state.confirmed }))
      publish({ state })
    })
    const arm = () => {
      window.clearTimeout(timer)
      timer = window.setTimeout(signalLost, rules.gap)
    }
    const hidden = () => { if (document.hidden) finish('interrupted') }
    const leaving = () => finish('interrupted')
    let checking = false
    const verify = async () => {
      if (checking || reason) return
      checking = true
      try {
        if (await incompatible(fence, controller.signal)) finish('revision')
      } finally { checking = false }
    }
    fence = await save(record({ ...current, status: 'running', confirmed: state.confirmed }, { type: 'started', before: state.confirmed }))
    end = finish
    publish({ state, eventPoint: undefined, owner: true, busy: false })
    document.addEventListener('visibilitychange', hidden)
    window.addEventListener('pagehide', leaving)
    window.addEventListener('online', verify)
    const revisionTimer = window.setInterval(verify, 60_000)
    try {
      hidden()
      if (!reason) {
        void verify()
        arm()
        unsubscribe = subscribePosition({
          fix: (point, sessionId) => enqueue(async () => {
            if (reason) return
            if (!point) {
              state = { ...state, candidate: undefined, status: 'indeterminate' }
              publish({ state })
              return
            }
            if (point.acquiredAt <= lastTimestamp || Date.now() - point.acquiredAt > 30_000) return
            lastTimestamp = point.acquiredAt
            const [next, events] = observe(state, fence.pasture.geometry, point, sessionId)
            if (state.latest !== next.latest) arm()
            if (events.length || fence.confirmed !== next.confirmed) {
              fence = await save(record({ ...fence, confirmed: next.confirmed }, ...events))
            }
            state = next
            const marked = events.some(event => event.type === 'entry' || event.type === 'exit' || event.type === 'changed')
            publish({ state, eventPoint: marked ? point : view.eventPoint })
          }),
          error: error => {
            if (error.code === 1) {
              publish({ notice: 'Permiso GPS denegado. Puedes cambiarlo en los ajustes del navegador.' })
              finish('interrupted')
            } else signalLost()
          },
        })
      }
      const result = await ended
      await queue
      await save(record({ ...fence, status: result === 'stopped' ? 'inactive' : result },
        { type: result, before: fence.confirmed }))
    } finally {
      finish('interrupted')
      end = undefined
      document.removeEventListener('visibilitychange', hidden)
      window.removeEventListener('pagehide', leaving)
      window.removeEventListener('online', verify)
      window.clearInterval(revisionTimer)
      publish({ state: initial, eventPoint: undefined, owner: false })
    }
  })
}
