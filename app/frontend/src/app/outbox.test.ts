import { describe, expect, it } from 'vitest'
import { ApiError } from '../api/http'
import { decode, dependencyProblem, prepare } from './outbox-contract'
import { classify } from './outbox'

const herd = () => ({ id: crypto.randomUUID(), name: 'Rebaño de prueba', head_count: null })
describe('Outbox', () => {
  it('freezes serialized identity and distinguishes zero from unknown', () => {
    const body = { ...herd(), head_count: 0 }
    const operation = prepare({ kind: 'herd', body })
    const original = JSON.stringify(body)
    body.head_count = 4
    expect(operation.body).toBe(original)
    expect(decode(operation).body.head_count).toBe(0)
    expect(decode(prepare({ kind: 'herd', body: herd() })).body.head_count).toBeNull()
  })

  it('rejects recovered requests with unsafe targets, unsupported schemas or altered identity', () => {
    const body = { id: crypto.randomUUID(), kind: 'count', observed_at: '2026-12-08T12:00:00-05:00', head_count: 0, base_version: 1 }
    const operation = prepare({ kind: 'count', target: crypto.randomUUID(), body })
    for (const invalid of [{ target: '../../plans' }, { schema: 2 }, { identity: crypto.randomUUID() }, { body: '{}' }])
      expect(() => decode({ ...operation, ...invalid } as typeof operation)).toThrow()
  })

  it('blocks missing, circular and unconfirmed dependencies', () => {
    const parent = prepare({ kind: 'herd', body: herd() })
    const child = prepare({ kind: 'herd', body: herd(), dependencies: [parent.id] })
    expect(dependencyProblem(child, [child])?.message).toMatch(/Falta/)
    expect(dependencyProblem(child, [parent, child])?.message).toMatch(/Primero/)
    expect(dependencyProblem(child, [{ ...parent, dependencies: [child.id] }, child])?.message).toMatch(/ciclo/)
    expect(dependencyProblem(child, [{ ...parent, state: 'confirmed' }, child])).toBeUndefined()
  })

  it('keeps ambiguous outcomes retryable and honors Retry-After', () => {
    expect(classify(new ApiError('timeout', ''), 1, 0, 0)).toMatchObject({ state: 'uncertain', retryAt: 1_000 })
    expect(classify(new ApiError('http', '', 503, undefined, '120'), 20, 0, 1)).toMatchObject({ state: 'uncertain', retryAt: 120_000 })
    expect(classify(new ApiError('http', '', 409, 'revision_conflict'), 1)).toMatchObject({ state: 'conflict' })
    expect(classify(new ApiError('http', '', 422), 1)).toMatchObject({ state: 'failed' })
  })
})
