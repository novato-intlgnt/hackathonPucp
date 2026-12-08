import { ApiError, domainUrl, request } from '../../api/http'
import { localTransaction } from '../../app/local-db'
import { classify, exclusive, OutboxError } from '../../app/outbox'
import { observedSerializerVersion, serializeObservedV1, type ObservedConsent } from './observed-serializer'
import { discardSession, getSession, sessionPoints } from './storage'

export type ObservedReceipt = { id: string; version: string; sha256: string; confirmed_at: string }
type ObservedOperation = {
  id: string
  identity: string
  serializer: 1
  selection: ObservedConsent
  sha256: string
  attempts: number
  state: 'pending' | 'sending' | 'uncertain' | 'conflict' | 'failed' | 'confirmed'
  retryAt?: number
  failure?: { code?: string }
  receipt?: ObservedReceipt
}
const key = (id: string) => 'observed:' + id
export const observedPath = '/v1/observed-routes'
export const observedOperation = (id: string) => localTransaction<ObservedOperation | undefined>('outbox', 'readonly', store => store.get(key(id)))
const persist = (op: ObservedOperation) => localTransaction('outbox', 'readwrite', store => store.put(op))
const fix = async (id: string, selection: ObservedConsent) => {
  const session = await getSession(id)
  if (!session) throw new OutboxError('El recorrido local ya no está disponible.')
  const bytes = new TextEncoder().encode(serializeObservedV1(session, await sessionPoints(id), selection))
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))
  return { bytes, sha256: Array.from(hash, byte => byte.toString(16).padStart(2, '0')).join('') }
}

// Mobility owns its view lock before taking Outbox. Outbox never takes the mobility lock.
export const prepareObserved = (id: string, selection: ObservedConsent) => exclusive(async () => {
  const existing = await observedOperation(id)
  if (existing && (!['failed', 'conflict'].includes(existing.state) ||
    ['observed_deleted', 'id_conflict'].includes(existing.failure?.code ?? ''))) return
  const { sha256 } = await fix(id, selection)
  await persist({ id: key(id), identity: id, serializer: observedSerializerVersion, selection, sha256, state: 'pending', attempts: 0 })
})

export const removeLocalObserved = (id: string) => exclusive(async () => {
  const op = await observedOperation(id)
  if (op && ['sending', 'uncertain'].includes(op.state))
    throw new OutboxError('Concilia el envío antes de eliminar el recorrido local.')
  if (op?.state === 'pending') throw new OutboxError('Cancela la preparación antes de eliminar el recorrido local.')
  await discardSession(id)
})

export const cancelObserved = (id: string) => exclusive(async () => {
  const op = await observedOperation(id)
  if (op?.state === 'pending' && !op.attempts)
    await localTransaction('outbox', 'readwrite', store => store.delete(key(id)))
})

export const sendObserved = (id: string, signal: AbortSignal, progress: (text: string) => void) => exclusive(async () => {
  const op = await observedOperation(id)
  if (!op || !['pending', 'sending', 'uncertain'].includes(op.state)) return
  if (op.retryAt && op.retryAt > Date.now()) throw new OutboxError('Espera unos segundos antes de reintentar.')
  progress('Verificando el recorrido…')
  const { bytes, sha256 } = await fix(id, op.selection)
  if (op.serializer !== observedSerializerVersion || sha256 !== op.sha256) {
    await persist({ ...op, state: op.attempts ? 'uncertain' : 'failed', failure: { code: 'local_hash_changed' } })
    throw new OutboxError(op.attempts
      ? 'La huella local cambió tras un intento. Conserva el recorrido mientras revisas su estado en el servidor.'
      : 'La huella local cambió. Revisa el recorrido y confirma una nueva intención.')
  }
  let body = new Blob([bytes], { type: 'application/json' })
  let gzip = false
  if (typeof CompressionStream !== 'undefined') {
    progress('Comprimiendo el recorrido…')
    const compressed = await new Response(body.stream().pipeThrough(new CompressionStream('gzip'))).blob()
    if (compressed.size <= 768 * 1024) {
      body = compressed
      gzip = true
    }
  }
  if (body.size > 3 * 1024 * 1024) throw new OutboxError('El recorrido supera el límite de envío.')
  signal.throwIfAborted()
  const sending = { ...op, state: 'sending' as const, attempts: op.attempts + 1, retryAt: undefined }
  await persist(sending)
  progress('Enviando y esperando el recibo…')
  let receipt: ObservedReceipt
  try {
    receipt = await request<ObservedReceipt>(observedPath, { urlFor: domainUrl, signal, upload: { body, gzip } })
    if (receipt.id !== id || receipt.sha256 !== sha256 || receipt.version !== '1' ||
      typeof receipt.confirmed_at !== 'string' || !receipt.confirmed_at.endsWith('Z') || !Number.isFinite(Date.parse(receipt.confirmed_at)))
      throw new ApiError('response', 'El recibo no coincide con el recorrido.')
  } catch (error) {
    const result = classify(error, sending.attempts)
    await persist({ ...sending, ...result })
    if (result.state === 'uncertain') throw new OutboxError('Falta confirmar el resultado. Reintenta para recuperar el recibo.')
    throw error
  }
  await persist({ ...sending, state: 'confirmed', failure: undefined, receipt })
})

type Deletion = { id: string; identity: string }
const deletionPrefix = 'observed:delete:'

export const pendingObservedDeletions = () =>
  localTransaction<Deletion[]>('outbox', 'readonly', store => store.getAll(IDBKeyRange.bound(deletionPrefix, deletionPrefix + '\uffff')))

export const deleteObserved = (id: string, signal: AbortSignal) => exclusive(async () => {
  const deletion = { id: deletionPrefix + id, identity: id }
  await localTransaction('outbox', 'readwrite', store => store.put(deletion))
  try {
    const receipt = await request<{ id: string; deleted_at: string }>(observedPath + '/' + id, {
      urlFor: domainUrl, method: 'DELETE', signal,
    })
    if (receipt.id !== id || typeof receipt.deleted_at !== 'string' || !Number.isFinite(Date.parse(receipt.deleted_at)))
      throw new ApiError('response', 'Falta confirmar la eliminación.')
    await localTransaction('outbox', 'readwrite', store => store.delete(deletion.id))
  } catch (error) {
    if (error instanceof ApiError && error.status === 404)
      await localTransaction('outbox', 'readwrite', store => store.delete(deletion.id))
    throw error
  }
})
