import { expect, it, vi } from 'vitest'
import { mocksEnabled, request } from './http'
import { createHerd } from '../features/herds/domain'

vi.hoisted(() => vi.stubEnv('VITE_ENABLE_MOCKS', 'false'))

it('no activa mocks ni reintenta en otro modo ante un fallo HTTP', async () => {
  vi.stubGlobal('window', { location: { origin: 'http://localhost' } })
  const fetch = vi.fn<typeof globalThis.fetch>().mockResolvedValue(new Response('{}', { status: 503 }))
  vi.stubGlobal('fetch', fetch)
  try {
    expect(mocksEnabled).toBe(false)
    await expect(request('/v1/forecasts', { query: { mode: 'live' }, fixture: 'demo' }))
      .rejects.toMatchObject({ status: 503 })
    expect(fetch).toHaveBeenCalledTimes(1)
    expect(new URL(fetch.mock.calls[0][0].toString()).searchParams.get('mode')).toBe('live')
    expect(new Headers(fetch.mock.calls[0][1]?.headers).has('X-Pastoreo-Fixture')).toBe(false)
  } finally {
    vi.unstubAllGlobals()
  }
})

it('mantiene una sola solicitud de dominio al origen configurado sin fallback', async () => {
  vi.stubEnv('VITE_DOMAIN_API_BASE_URL', 'http://127.0.0.1:8001/api')
  vi.stubGlobal('window', { location: { origin: 'http://localhost' } })
  const fetch = vi.fn<typeof globalThis.fetch>().mockRejectedValue(new TypeError('offline'))
  vi.stubGlobal('fetch', fetch)
  const data = { id: '11111111-1111-4111-8111-111111111111', name: 'Ladera', head_count: null }
  try {
    await expect(createHerd(data, 'conflict')).rejects.toMatchObject({ kind: 'network' })
    expect(fetch).toHaveBeenCalledTimes(1)
    expect(fetch.mock.calls[0][0].toString()).toBe('http://127.0.0.1:8001/api/v1/herds')
    expect(fetch.mock.calls[0][1]).toMatchObject({ method: 'POST', body: JSON.stringify(data) })
    expect(new Headers(fetch.mock.calls[0][1]?.headers).has('X-Pastoreo-Fixture')).toBe(false)
  } finally {
    vi.unstubAllGlobals()
    vi.stubEnv('VITE_DOMAIN_API_BASE_URL', undefined)
  }
})
