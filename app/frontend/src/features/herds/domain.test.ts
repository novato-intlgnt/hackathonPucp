import { afterAll, beforeAll, expect, it, vi } from 'vitest'
import { setupServer } from 'msw/node'
import { domainUrl, request } from '../../api/http'
import { herdHandlers } from '../../mocks/herds'
import { createHerd, registration, validateDraft, type HerdPage } from './domain'
import { parseGeometry } from './geometry'

const origin = 'http://localhost'
const server = setupServer(...herdHandlers(origin, 0))
vi.hoisted(() => vi.stubEnv('VITE_ENABLE_MOCKS', 'true'))

beforeAll(() => {
  vi.stubGlobal('window', { location: { origin } })
  server.listen({ onUnhandledRequest: 'error' })
})
afterAll(() => {
  server.close()
  vi.unstubAllGlobals()
  vi.unstubAllEnvs()
})

it('valida límites y conserva la distinción entre cantidad desconocida y cero', () => {
  expect(validateDraft({ name: '  ', count: '1e3' })).toEqual({ name: expect.any(String), count: expect.any(String) })
  expect(validateDraft({ name: 'a'.repeat(121), count: '2147483648' })).toEqual({ name: expect.any(String), count: expect.any(String) })
  expect(validateDraft({ name: 'Rebaño 🐑', count: '2147483647' })).toEqual({ name: undefined, count: undefined })
  expect(registration({ name: ' Ladera ', count: '' })).toMatchObject({ name: 'Ladera', head_count: null })
  expect(registration({ name: 'Ladera', count: '0' })).toMatchObject({ head_count: 0 })
})

it('conserva el UUID y los datos tras un fallo de red y reintenta de forma idempotente', async () => {
  const draft = { name: 'Ladera de prueba', count: '0' }
  const id = 'a1111111-1111-4111-8111-111111111111'
  const makeId = vi.fn(() => id)
  const previous = registration(draft, undefined, makeId)
  await expect(createHerd(previous, 'interrupted')).rejects.toMatchObject({ kind: 'network' })
  const retry = registration(draft, previous, makeId)
  expect(retry).toBe(previous)
  expect(makeId).toHaveBeenCalledTimes(1)
  const created = await createHerd(retry, '')
  expect(created).toMatchObject({ id, head_count: 0, version: 1, archived_at: null })
  await expect(createHerd(previous, '')).resolves.toEqual(created)
  await expect(createHerd({ ...retry, name: 'Otro nombre' }, '')).rejects.toMatchObject({ status: 409, code: 'id_conflict' })
  await expect(request('/v1/herds/' + id, { urlFor: domainUrl })).resolves.toEqual(created)
})

it('respeta el cursor, detalle ausente y el escenario vacío', async () => {
  const first = await request<HerdPage>('/v1/herds', { urlFor: domainUrl, query: { limit: 1 } })
  expect(first.herds).toHaveLength(1)
  expect(first.next_cursor).toBe(first.herds[0].id)
  const second = await request<HerdPage>('/v1/herds', { urlFor: domainUrl, query: { limit: 1, after: first.next_cursor! } })
  expect(second.herds[0].id > first.herds[0].id).toBe(true)
  expect(second.herds[0].head_count).toBeNull()
  await expect(request('/v1/herds', { urlFor: domainUrl, fixture: 'empty' })).resolves.toEqual({ herds: [], next_cursor: null })
  await expect(request('/v1/herds/99999999-9999-4999-8999-999999999999', { urlFor: domainUrl }))
    .rejects.toMatchObject({ status: 404, code: 'not_found' })
  await expect(request('/v1/herds', { urlFor: domainUrl, query: { limit: 101 } })).rejects.toMatchObject({ status: 422 })
})

it('cierra y orienta polígonos GeoJSON y conserva el orden longitud/latitud de líneas', () => {
  expect(parseGeometry('pastures', '-75,-12\n-75,-11\n-74,-12')).toEqual({
    type: 'Polygon', coordinates: [[[-75, -12], [-74, -12], [-75, -11], [-75, -12]]],
  })
  expect(parseGeometry('routes', '-75,-12\n-74,-11')).toEqual({
    type: 'LineString', coordinates: [[-75, -12], [-74, -11]],
  })
})

it.each(['', '181,0\n0,0', '0,0\n0,0\n1,1', '0,0\n1,1\n0,1\n1,0', '0,0\n1,1\n2,2'])(
  'rechaza polígonos inválidos (%s)', (input) => expect(() => parseGeometry('pastures', input)).toThrow(),
)
