import { afterEach, expect, it, vi } from 'vitest'
import { domainUrl, request } from './http'

const origin = 'http://127.0.0.1:5173'
const options = { urlFor: domainUrl, method: 'PUT' as const, body: { base_version: '9007199254740993' } }

afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

it('envía PUT al dominio y preserva la revisión decimal y el error estructurado', async () => {
  vi.stubGlobal('window', { location: { origin } })
  const fetch = vi.fn(async () => Response.json({ code: 'revision_conflict' }, { status: 409 }))
  vi.stubGlobal('fetch', fetch)
  await expect(request('/v1/zones/test', options)).rejects.toMatchObject({ status: 409, code: 'revision_conflict' })
  expect(fetch).toHaveBeenCalledWith(new URL(origin + '/domain-api/v1/zones/test'), expect.objectContaining({
    method: 'PUT', body: '{"base_version":"9007199254740993"}',
  }))
})

it('distingue cancelación, timeout y respuesta ilegible', async () => {
  vi.useFakeTimers()
  vi.stubGlobal('window', { location: { origin } })
  vi.stubGlobal('fetch', async (_: URL, { signal }: RequestInit) => new Promise((_, reject) => {
    signal?.addEventListener('abort', () => reject(signal.reason), { once: true })
  }))
  const controller = new AbortController()
  const cancelled = expect(request('/v1/herds', { signal: controller.signal })).rejects.toBe('salir')
  controller.abort('salir')
  await cancelled
  const expired = expect(request('/v1/herds')).rejects.toMatchObject({ kind: 'timeout' })
  await vi.advanceTimersByTimeAsync(8_000)
  await expired
  vi.stubGlobal('fetch', async () => new Response('<html/>'))
  await expect(request('/v1/herds')).rejects.toMatchObject({ kind: 'response' })
})
