import { message } from '../i18n/runtime'
export const mocksEnabled = import.meta.env.VITE_ENABLE_MOCKS === 'true'

type ErrorKind = 'http' | 'network' | 'timeout' | 'response' | 'pending'
type RequestOptions = {
  urlFor?: typeof apiUrl
  signal?: AbortSignal
  query?: Record<string, string | number>
  fixture?: string
  method?: 'PUT' | 'DELETE'
  upload?: { body: Blob; gzip: boolean }
  body?: unknown
  serializedBody?: string
}

export class ApiError extends Error {
  constructor(readonly kind: ErrorKind, detail: string | Error, readonly status?: number, readonly code?: string, readonly retryAfter?: string | null) {
    super(typeof detail === 'string' ? detail : detail.message, { cause: detail })
    this.name = 'ApiError'
  }
}

export function apiUrl(path: string, origin: string) {
  const base = (import.meta.env.VITE_API_BASE_URL?.trim() || '/api').replace(/\/+$/, '')
  return new URL(base + path, origin)
}

export function domainUrl(path: string, origin: string) {
  const base = (import.meta.env.VITE_DOMAIN_API_BASE_URL?.trim() || '/domain-api').replace(/\/+$/, '')
  return new URL(base + path, origin)
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const url = (options.urlFor ?? apiUrl)(path, window.location.origin)
  for (const [key, value] of Object.entries(options.query ?? {})) url.searchParams.set(key, String(value))
  const timeout = new AbortController()
  const timer = setTimeout(() => timeout.abort(), options.upload ? 245_000 : 8_000)
  const signal = options.signal ? AbortSignal.any([options.signal, timeout.signal]) : timeout.signal
  const headers = new Headers({ Accept: 'application/json' })
  if (mocksEnabled && options.fixture) headers.set('X-Pastoreo-Fixture', options.fixture)
  const bodyText = options.serializedBody ?? (options.body === undefined ? undefined : JSON.stringify(options.body))
  if (options.upload?.gzip) headers.set('Content-Encoding', 'gzip')
  if (bodyText !== undefined || options.upload) headers.set('Content-Type', 'application/json')

  try {
    const response = await fetch(url, {
      signal, headers, cache: 'no-store',
      method: options.method ?? (bodyText === undefined && !options.upload ? 'GET' : 'POST'),
      body: options.upload?.body ?? bodyText,
    })
    if (response.status === 202) {
      throw new ApiError('pending', message('api.error.pending'), 202)
    }
    const body: unknown = await response.json().catch((error: unknown) => {
      if (signal.aborted) throw error
      return undefined
    })
    if (!response.ok) {
      const failure = body as { code?: unknown; detail?: unknown } | undefined
      throw new ApiError('http',
        typeof failure?.detail === 'string' ? failure.detail : 'El servicio no pudo completar la consulta.',
        response.status, typeof failure?.code === 'string' ? failure.code : undefined, response.headers.get('Retry-After'))
    }
    if (body === null || typeof body !== 'object') {
      throw new ApiError('response', message('api.error.unreadable'))
    }
    return body as T
  } catch (error) {
    if (options.signal?.aborted) throw options.signal.reason
    if (timeout.signal.aborted) throw new ApiError('timeout', message('api.error.timeout'))
    if (error instanceof ApiError) throw error
    throw new ApiError('network', message('api.error.network'))
  } finally {
    clearTimeout(timer)
  }
}
