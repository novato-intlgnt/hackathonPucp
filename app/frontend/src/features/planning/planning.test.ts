import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest'
import { setupServer } from 'msw/node'
import { QueryClient } from '@tanstack/react-query'
import { planningHandlers } from '../../mocks/planning'
import { evaluatePlan, planningError, savedPlan, savedPlans, savePlan } from './api'
import type { PlanRequest, Preference } from './contracts'
import { buildAlternatives, windowTicks } from './draft'

vi.hoisted(() => vi.stubEnv('VITE_ENABLE_MOCKS', 'true'))

const origin = 'http://localhost'
const server = setupServer(...planningHandlers(origin))
const from = '2024-07-30T21:00:00Z'
const to = '2024-07-31T03:00:00Z'
const body: PlanRequest = {
  id: '12345678-1234-4234-8234-123456789012', snapshot_id: 'f'.repeat(64),
  alternatives: [{ id: '12345678-1234-4234-8234-123456789013', from, to,
    herd: { id: '11111111-1111-4111-8111-111111111111', version: 1 },
    zone: { id: '44444444-4444-4444-8444-444444444444', version: '9007199254740993' } }],
}

beforeAll(() => { vi.stubGlobal('window', { location: { origin } }); server.listen({ onUnhandledRequest: 'error' }) })
afterAll(() => { server.close(); vi.unstubAllGlobals(); vi.unstubAllEnvs() })

describe('cliente P03', () => {
  it('valida la alineación, el cruce UTC, duración, criterios y límites', () => {
    expect(windowTicks(from, to)).toEqual([from, '2024-07-31T00:00:00Z', to])
    expect(windowTicks(to, from)).toEqual([])
    expect(windowTicks(from, '2024-08-02T21:00:00Z')).toEqual([])
    expect(windowTicks('2024-02-30T00:00:00Z', to)).toEqual([])
    expect(windowTicks('2024-07-30T22:00:00Z', to)).toEqual([])
    const criterion: Preference = { scope: 'zone', metric: 'wind_speed_m_s', statistic: 'max', direction: 'minimize' }
    const draft = { ...body.alternatives[0], constraints: [] }
    expect(() => buildAlternatives([draft], [criterion, criterion])).toThrow('distinto')
    expect(() => buildAlternatives([{ ...draft, constraints: [{ scope: 'zone', metric: 'temperature_c',
      statistic: 'max', operator: 'at_most', limit: 'Infinity' }] }], [])).toThrow('límite técnico')
    expect(buildAlternatives([draft], [])).toEqual(body.alternatives)
  })

  it('conserva revisiones, procedencia, faltantes y exclusiones en comparación temporal', async () => {
    const result = await evaluatePlan(body, new AbortController().signal, 'partial')
    expect(result.request).toEqual(body)
    expect(result.snapshot.snapshot_id).toBe('gfs-fixture')
    expect(result.snapshot.forecast_id).toBe(body.snapshot_id)
    expect(result.results[0].territories.zone.missing_hours).toEqual(['2024-07-31T00:00:00Z'])
    expect(result.comparison.excluded[body.alternatives[0].id]).toBe('incomplete_or_constraint')
    expect(result.comparison.selected).toBeNull()
  })

  it('guarda una alternativa, reintenta con el mismo recibo y consulta por UUID', async () => {
    const save = { ...body, id: '12345678-1234-4234-8234-123456789014' }
    const first = await savePlan(save)
    expect(first.id).not.toBe(body.id)
    expect(await savePlan(save)).toEqual(first)
    await expect(savePlan({ ...save, alternatives: [{ ...save.alternatives[0], to: from }] })).rejects.toMatchObject({ status: 409 })
    const client = new QueryClient()
    expect(await client.fetchQuery(savedPlan(save.id))).toEqual(first)
    await expect(client.fetchQuery(savedPlan(body.id))).rejects.toMatchObject({ status: 404 })
    client.clear()
  })

  it('recupera el recibo tras perder la respuesta a una escritura', async () => {
    const save = { ...body, id: '12345678-1234-4234-8234-123456789015' }
    await expect(savePlan(save, 'save_interrupted')).rejects.toMatchObject({ kind: 'network' })
    expect(await savePlan(save, 'save_interrupted')).toMatchObject({ id: save.id, evaluation: { request: save } })
  })

  it('distingue el plan guardado de la carga del snapshot', async () => {
    const save = { ...body, id: '12345678-1234-4234-8234-123456789016' }
    expect(await savePlan(save, 'stored_without_snapshot')).toMatchObject({ id: save.id, snapshot_available: false })
  })

  it('recarga el listado tras guardar y permite reintentar una lectura interrumpida', async () => {
    const client = new QueryClient()
    try {
      const herd = '33333333-3333-4333-8333-333333333333'
      const query = savedPlans(herd, null)
      await expect(client.fetchQuery(query)).resolves.toEqual({ plans: [], next_cursor: null })
      await expect(client.fetchQuery(savedPlans(herd, null, 'interrupted'))).rejects.toMatchObject({ kind: 'network' })
      const save = { ...body, id: '12345678-1234-4234-8234-123456789017',
        alternatives: [{ ...body.alternatives[0], herd: { id: herd, version: 1 } }] }
      const receipt = await savePlan(save)
      await client.invalidateQueries({ queryKey: query.queryKey })
      await expect(client.fetchQuery(query)).resolves.toEqual({ plans: [{
        id: save.id, evaluated_at: receipt.evaluated_at, herd_id: herd, zone_id: save.alternatives[0].zone.id,
        from, to, forecast_id: save.snapshot_id, status: receipt.evaluation.results[0].status, snapshot_available: true,
      }], next_cursor: null })
    } finally {
      client.clear()
    }
  })

  it('respeta la cancelación del cliente', async () => {
    const controller = new AbortController()
    const operation = evaluatePlan(body, controller.signal)
    controller.abort()
    await expect(operation).rejects.toMatchObject({ name: 'AbortError' })
  })

  it.each([['snapshot_unavailable', 503], ['revision_conflict', 409], ['interrupted', undefined]] as const)(
    'distingue %s', async (scenario, status) => {
      const operation = evaluatePlan(body, new AbortController().signal, scenario)
      await expect(operation).rejects.toMatchObject({ status })
      await operation.catch((error: unknown) => expect(planningError(error)).toMatch(/cargado|revisión|conexión/))
    })
})
