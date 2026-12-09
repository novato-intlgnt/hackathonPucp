import { message } from '../i18n/runtime'
﻿import { maxCount, uuidV4, validName } from '../features/herds/domain'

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
const date = (value: unknown) => typeof value === 'string'
  && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-]\d\d:\d\d)$/.test(value)
  && Number.isFinite(Date.parse(value))
const uuid = (value: unknown): value is string => typeof value === 'string' && uuidV4.test(value)
const count = (value: unknown) => typeof value === 'number' && Number.isInteger(value) && value >= 0 && value <= maxCount
const revision = (value: unknown) => typeof value === 'number' && Number.isSafeInteger(value) && value > 0
const name = (value: unknown) => typeof value === 'string' && validName(value)
const keys = (value: object, allowed: string) => Object.keys(value).every((key) => allowed.split(' ').includes(key))
const territorialRevision = (value: unknown) => typeof value === 'string' && /^[1-9]\d*$/.test(value)
function criterion(value: unknown): value is Record<string, unknown> {
  if (!value || typeof value !== 'object') return false
  const { scope, metric, statistic } = value as Record<string, unknown>
  return (scope === 'zone' || scope === 'route')
    && typeof metric === 'string' && ['temperature_c', 'relative_humidity_pct', 'wind_speed_m_s'].includes(metric)
    && typeof statistic === 'string' && ['min', 'max', 'mean'].includes(statistic)
}

export function decode(op: Operation) {
  if (!op || op.schema !== 1 || !uuid(op.id) || !uuid(op.identity)
    || !states.includes(op.state) || !Number.isFinite(new Date(op.created).getTime())
    || !Number.isSafeInteger(op.attempts) || op.attempts < 0
    || !Array.isArray(op.dependencies) || !op.dependencies.every(uuid)
    || typeof op.body !== 'string' || op.body.length > 512 * 1024) throw new Error('Operación local inválida.')
  const body = JSON.parse(op.body)
  const record = op.kind === 'count' || op.kind === 'observation'
  if (body?.id !== op.identity || (record ? !uuid(op.target) : op.target !== undefined)) throw new Error('Identidad local inválida.')
  switch (op.kind) {
    case 'herd':
      if (keys(body, 'id name head_count') && name(body.name) && (body.head_count === null || count(body.head_count))) return { path: '/v1/herds', body }
      break
    case 'count':
      if (keys(body, 'id kind observed_at head_count base_version') && body.kind === op.kind
        && date(body.observed_at) && count(body.head_count) && revision(body.base_version))
        return { path: '/v1/herds/' + op.target + '/records', body }
      break
    case 'observation':
      if (keys(body, 'id kind observed_at text') && body.kind === op.kind
        && date(body.observed_at) && typeof body.text === 'string' && body.text.trim() && [...body.text].length <= 1000)
        return { path: '/v1/herds/' + op.target + '/records', body }
      break
    case 'pasture':
      if (keys(body, 'id name geometry') && name(body.name) && body.geometry?.type === 'Polygon'
        && keys(body.geometry, 'type coordinates') && Array.isArray(body.geometry.coordinates)
        && body.geometry.coordinates.length === 1 && Array.isArray(body.geometry.coordinates[0])
        && body.geometry.coordinates[0].length >= 4 && body.geometry.coordinates[0].length <= 101
        && body.geometry.coordinates[0].every((point: unknown) => Array.isArray(point) && point.length === 2
          && point.every(Number.isFinite) && Math.abs(point[0]) <= 180 && Math.abs(point[1]) <= 90))
        return { path: '/v1/zones', body }
      break
    case 'plan': {
      const alternative = Array.isArray(body.alternatives) && body.alternatives.length === 1 && body.alternatives[0]
      if (keys(body, 'id snapshot_id alternatives preferences') && typeof body.snapshot_id === 'string' && /^[a-f0-9]{64}$/.test(body.snapshot_id)
        && alternative && keys(alternative, 'id herd zone route from to constraints')
        && uuid(alternative.id) && date(alternative.from) && date(alternative.to)
        && uuid(alternative.herd?.id) && revision(alternative.herd.version) && keys(alternative.herd, 'id version')
        && uuid(alternative.zone?.id) && territorialRevision(alternative.zone.version) && keys(alternative.zone, 'id version')
        && (alternative.route === undefined || (uuid(alternative.route?.id) && territorialRevision(alternative.route.version) && keys(alternative.route, 'id version')))
        && (alternative.constraints === undefined || (Array.isArray(alternative.constraints) && alternative.constraints.every((item: unknown) =>
          criterion(item) && keys(item, 'scope metric statistic operator limit')
          && (item.operator === 'at_most' || item.operator === 'at_least') && Number.isFinite(item.limit))))
        && (body.preferences === undefined || (Array.isArray(body.preferences) && body.preferences.every((item: unknown) =>
          criterion(item) && keys(item, 'scope metric statistic direction') && (item.direction === 'minimize' || item.direction === 'maximize')))))
        return { path: '/v1/plans', body }
    }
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
  function check(id: string): Error | undefined {
    if (visiting.has(id)) return message('sync.dependency.cycle')
    const item = byId.get(id)
    if (!item) return message('sync.dependency.missing')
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
    ? message('sync.dependency.confirm') : undefined)
}
