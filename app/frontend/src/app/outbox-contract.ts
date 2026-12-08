import { maxCount, uuidV4, validName } from '../features/herds/domain'

export type Kind = 'herd' | 'count' | 'observation' | 'pasture' | 'plan'
export type State = 'pending' | 'sending' | 'uncertain' | 'confirmed' | 'blocked' | 'conflict' | 'failed' | 'cancelled'
export type Intent = { kind: Kind; target?: string; body: unknown; dependencies?: string[] }
export type Operation = {
  schema: 1; id: string; kind: Kind; target?: string; identity: string; body: string
  dependencies: string[]; created: number; attempts: number; state: State
  lastAttempt?: number; retryAt?: number; failure?: { kind: string; code?: string; status?: number }
  receipt?: { id: string; confirmedAt: number }
}
const states: State[] = ['pending', 'sending', 'uncertain', 'confirmed', 'blocked', 'conflict', 'failed', 'cancelled']
const date = (value: unknown) => typeof value === 'string' && Number.isFinite(Date.parse(value))
const uuid = (value: unknown): value is string => typeof value === 'string' && uuidV4.test(value)
const count = (value: unknown) => typeof value === 'number' && Number.isInteger(value) && value >= 0 && value <= maxCount
const revision = (value: unknown) => typeof value === 'number' && Number.isSafeInteger(value) && value > 0
const name = (value: unknown) => typeof value === 'string' && validName(value)

export function decode(op: Operation) {
  if (!op || op.schema !== 1 || !uuid(op.id) || !uuid(op.identity)
    || !states.includes(op.state) || !Number.isSafeInteger(op.created)
    || !Number.isSafeInteger(op.attempts) || op.attempts < 0
    || !Array.isArray(op.dependencies) || !op.dependencies.every(uuid)
    || typeof op.body !== 'string' || op.body.length > 512 * 1024) throw new Error('Operación local inválida.')
  const body = JSON.parse(op.body)
  const record = op.kind === 'count' || op.kind === 'observation'
  if (body?.id !== op.identity || (record ? !uuid(op.target) : op.target !== undefined)) throw new Error('Identidad local inválida.')
  switch (op.kind) {
    case 'herd':
      if (name(body.name) && (body.head_count === null || count(body.head_count))) return { path: '/v1/herds', body }
      break
    case 'count':
      if (body.kind === op.kind && date(body.observed_at) && count(body.head_count) && revision(body.base_version))
        return { path: '/v1/herds/' + op.target + '/records', body }
      break
    case 'observation':
      if (body.kind === op.kind && date(body.observed_at) && typeof body.text === 'string' && body.text.trim() && [...body.text].length <= 1000)
        return { path: '/v1/herds/' + op.target + '/records', body }
      break
    case 'pasture':
      if (name(body.name) && body.geometry?.type === 'Polygon' && Array.isArray(body.geometry.coordinates)
        && body.geometry.coordinates.length === 1 && Array.isArray(body.geometry.coordinates[0])
        && body.geometry.coordinates[0].length >= 4 && body.geometry.coordinates[0].length <= 101
        && body.geometry.coordinates[0].every((point: unknown) => Array.isArray(point) && point.length === 2
          && point.every(Number.isFinite) && Math.abs(point[0]) <= 180 && Math.abs(point[1]) <= 90))
        return { path: '/v1/zones', body }
      break
    case 'plan':
      if (typeof body.snapshot_id === 'string' && /^[a-f0-9]{64}$/.test(body.snapshot_id)
        && Array.isArray(body.alternatives) && body.alternatives.length === 1 && uuid(body.alternatives[0]?.herd?.id)
        && uuid(body.alternatives[0]?.zone?.id)) return { path: '/v1/plans', body }
  }
  throw new Error('Contenido local inválido.')
}

export function prepare(intent: Intent): Operation {
  const op: Operation = {
    schema: 1, id: crypto.randomUUID(), kind: intent.kind, target: intent.target,
    identity: (intent.body as { id: string }).id, body: JSON.stringify(intent.body),
    dependencies: [...(intent.dependencies ?? [])], created: Date.now(), attempts: 0, state: 'pending',
  }
  decode(op)
  return op
}

export function dependencyProblem(op: Operation, operations: Operation[]) {
  const byId = new Map(operations.map((item) => [item.id, item]))
  const visiting = new Set<string>()
  const checked = new Set<string>()
  function check(id: string): string | undefined {
    if (visiting.has(id)) return 'Las dependencias forman un ciclo.'
    const item = byId.get(id)
    if (!item) return 'Falta una operación requerida.'
    if (checked.has(id)) return
    visiting.add(id)
    for (const dependency of item.dependencies) {
      const problem = check(dependency)
      if (problem) return problem
    }
    visiting.delete(id)
    checked.add(id)
  }
  return check(op.id) ?? (op.dependencies.some((id) => byId.get(id)?.state !== 'confirmed')
    ? 'Primero confirma las operaciones requeridas.' : undefined)
}
