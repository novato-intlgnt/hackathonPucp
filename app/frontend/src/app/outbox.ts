import { ApiError, domainUrl, mocksEnabled, request } from '../api/http'
import { receipt as planReceipt } from '../features/planning/api'
import type { SavedPlan } from '../features/planning/contracts'
import { LocalDatabaseBlocked, localTransaction } from './local-db'
import { decode, dependencyProblem, prepare, type Intent, type Operation } from './outbox-contract'

const read = <T>(run: (store: IDBObjectStore) => IDBRequest<T>) => localTransaction('outbox', 'readonly', run)
const write = <T>(run: (store: IDBObjectStore) => IDBRequest<T>) => localTransaction('outbox', 'readwrite', run)
export const listOperations = () => read<Operation[]>((store) => store.getAll()).then(ops => ops.filter(op => !op.id.startsWith('observed:')))
const persist = (op: Operation) => write((store) => store.put(op))

export class OutboxError extends Error {}

export async function exclusive<T>(action: () => Promise<T>) {
  if (!navigator.locks) throw new OutboxError('Este navegador no admite el envío coordinado entre pestañas.')
  return await navigator.locks.request(`pastoreo-outbox-${mocksEnabled ? 'demo' : 'real'}`, action)
}

export function classify(error: unknown, attempts: number, now = Date.now(), random = Math.random()) {
  const failure = error instanceof ApiError ? error : new ApiError('response', 'Falta confirmar la respuesta.')
  const { kind, status, code, retryAfter } = failure
  const details = { kind, status, code }
  if (status === 409) return { state: 'conflict', failure: details } as const
  if (status && status >= 400 && status < 500 && ![408, 425, 429].includes(status))
    return { state: 'failed', failure: details } as const
  const delay = Math.min(60_000, 1000 * 2 ** Math.min(attempts, 6)) * (0.5 + random / 2)
  const serverTime = retryAfter && (/^\d+$/.test(retryAfter) ? now + Number(retryAfter) * 1000 : Date.parse(retryAfter))
  return { state: 'uncertain', failure: details, retryAt: Math.max(now + delay, Number(serverTime) || 0) } as const
}

async function send<T>(op: Operation): Promise<T> {
  const { path, body } = decode(op)
  if (!['pending', 'sending', 'uncertain', 'blocked'].includes(op.state))
    throw new OutboxError('Consulta el estado del registro en Trabajo pendiente.')
  if (op.retryAt && op.retryAt > Date.now()) throw new OutboxError('Espera antes de volver a intentar el envío.')
  const problem = op.dependencies.length && dependencyProblem(op, await listOperations())
  if (problem) {
    await persist({ ...op, state: 'blocked' })
    throw new OutboxError(problem)
  }
  const sending: Operation = { ...op, state: 'sending', lastAttempt: Date.now(), attempts: op.attempts + 1, retryAt: undefined }
  await persist(sending)
  let result: T
  try {
    result = await request<T>(path, { urlFor: domainUrl, serializedBody: op.body })
    const value = result as { id?: string; record?: { id?: string; kind?: string; herd_id?: string } }
    if (op.kind === 'plan') planReceipt(result as SavedPlan, op.identity, body.snapshot_id)
    else if (op.target ? value.record?.id !== op.identity || value.record.kind !== op.kind || value.record.herd_id !== op.target : value.id !== op.identity)
      throw new ApiError('response', 'El servicio devolvió un recibo inesperado.')
  } catch (error) {
    await persist({ ...sending, ...classify(error, sending.attempts) })
    throw error
  }
  await persist({ ...sending, state: 'confirmed', failure: undefined, receipt: { id: op.identity, confirmedAt: Date.now() } })
  return result
}

export function submitOperation<T>(intent: Intent, defer = false): Promise<T | undefined> {
  return exclusive(async () => {
    const candidate = prepare(intent)
    const existing = (await listOperations()).find((op) => op.kind === candidate.kind && op.identity === candidate.identity && op.target === candidate.target)
    if (existing && existing.body !== candidate.body) throw new OutboxError('La operación original conserva otros datos. Revísala en Trabajo pendiente.')
    const op = existing ?? candidate
    if (!existing) await write((store) => store.add(op))
    if (!defer) return send<T>(op)
  }).catch((error: unknown) => {
    if (error instanceof ApiError || error instanceof OutboxError) throw error
    if (error instanceof LocalDatabaseBlocked) throw new OutboxError(error.message)
    throw new OutboxError(error instanceof DOMException && error.name === 'QuotaExceededError'
      ? 'Falta espacio local. Revisa Trabajo pendiente antes de repetir la operación.'
      : 'No se pudo actualizar el almacenamiento local. Revisa Trabajo pendiente.')
  })
}

export function retryOperation(id: string) {
  return exclusive(async () => {
    const op = await read<Operation | undefined>((store) => store.get(id))
    if (op && !id.startsWith('observed:')) await send(op)
  })
}

export function cancelOperation(id: string) {
  return exclusive(async () => {
    const op = await read<Operation | undefined>((store) => store.get(id))
    if (!op || id.startsWith('observed:') || op.attempts || !['pending', 'blocked'].includes(op.state))
      throw new OutboxError('Este registro podría haberse enviado. Consulta su estado antes de continuar.')
    await persist({ ...op, state: 'cancelled' })
  })
}
