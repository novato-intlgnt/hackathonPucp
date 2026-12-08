import { delay, http, HttpResponse } from 'msw'
import { domainUrl } from '../api/http'
import { maxCount, uuidV4, validName, type Herd } from '../features/herds/domain'

const initial: [string, string, number | null][] = [
  ['11111111-1111-4111-8111-111111111111', 'Ladera alta', 26],
  ['22222222-2222-4222-8222-222222222222', 'Quebrada del sauce', null],
  ['33333333-3333-4333-8333-333333333333', 'Corral de descanso', 0],
]

export const demoHerds: Herd[] = initial.map(([id, name, head_count]) => ({
  id, name, head_count, version: 1,
  created_at: '2026-12-07T15:00:00Z', updated_at: '2026-12-07T15:00:00Z', archived_at: null,
}))

const problem = (status: number, code: string) => HttpResponse.json({ code, detail: code }, { status })

export function herdHandlers(origin: string, latency: number, demo = new Map(demoHerds.map((herd) => [herd.id, herd]))) {
  const path = domainUrl('/v1/herds', origin).href
  const empty = new Map<string, Herd>()
  const fixture = (request: Request) => request.headers.get('X-Pastoreo-Fixture')
  const recordsFor = (request: Request) => fixture(request) === 'empty' ? empty : demo

  return [
    http.get(path, async ({ request }) => {
      await delay(latency)
      if (fixture(request) === 'interrupted') return HttpResponse.error()
      const query = new URL(request.url).searchParams
      const after = query.get('after') ?? ''
      const limit = query.get('limit') ?? '50'
      if ((query.has('after') && !uuidV4.test(after)) || !/^([1-9][0-9]?|100)$/.test(limit)
        || [...query].some(([key]) => !['after', 'limit'].includes(key) || query.getAll(key).length !== 1)) {
        return problem(422, 'invalid_input')
      }
      const rows = [...recordsFor(request).values()]
        .filter((row) => row.id > after).sort((a, b) => a.id.localeCompare(b.id))
      const herds = rows.slice(0, Number(limit))
      return HttpResponse.json({ herds, next_cursor: rows.length > herds.length ? herds.at(-1)?.id : null })
    }),
    http.get(path + '/:id', async ({ params, request }) => {
      await delay(latency)
      if (fixture(request) === 'interrupted') return HttpResponse.error()
      if (typeof params.id !== 'string' || !uuidV4.test(params.id) || new URL(request.url).search) return problem(422, 'invalid_input')
      const row = recordsFor(request).get(params.id)
      return row ? HttpResponse.json(row) : problem(404, 'not_found')
    }),
    http.post(path, async ({ request }) => {
      await delay(latency)
      if (fixture(request) === 'interrupted') return HttpResponse.error()
      if (new URL(request.url).search) return problem(422, 'invalid_input')
      if (!/^application\/json(?:;|$)/i.test(request.headers.get('Content-Type') ?? '')) return problem(415, 'unsupported_media_type')
      const raw = await request.text()
      if (new TextEncoder().encode(raw).length > 4096) return problem(413, 'payload_too_large')
      let body: Record<string, unknown> | null
      try { body = JSON.parse(raw) } catch { return problem(422, 'invalid_input') }
      if (!body || typeof body.id !== 'string' || !uuidV4.test(body.id)
        || typeof body.name !== 'string' || !validName(body.name)
        || Object.keys(body).some((key) => !['id', 'name', 'head_count'].includes(key))) return problem(422, 'invalid_input')
      const count = body.head_count ?? null
      if (count !== null && (typeof count !== 'number' || !Number.isInteger(count) || count < 0 || count > maxCount)) {
        return problem(422, 'invalid_input')
      }
      const name = body.name.trim()
      const records = recordsFor(request)
      const existing = records.get(body.id)
      if (fixture(request) === 'conflict' || (existing && (existing.name !== name || existing.head_count !== count))) {
        return problem(409, 'id_conflict')
      }
      if (existing) return HttpResponse.json(existing)
      const now = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')
      const herd: Herd = { id: body.id, name, head_count: count, version: 1, created_at: now, updated_at: now, archived_at: null }
      records.set(herd.id, herd)
      return HttpResponse.json(herd, { status: 201, headers: { Location: '/api/v1/herds/' + herd.id } })
    }),
  ]
}
