import { expect, it, vi } from 'vitest'
import { mocksEnabled, request } from './http'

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
