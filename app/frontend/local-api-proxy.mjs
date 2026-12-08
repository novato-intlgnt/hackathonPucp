import { request } from 'node:http'

const proxy = (req, res, next) => {
  const path = req.url ?? ''
  const pathname = path.split('?')[0]
  const domain = pathname.startsWith('/domain-api/v1/')
  if (!domain && !pathname.startsWith('/api/')) return next()

  const fail = (status, code, detail) => {
    if (res.headersSent) return res.destroy()
    res.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', Connection: 'close' })
    res.end(JSON.stringify({ code, detail }))
  }
  const host = `127.0.0.1:${req.socket.localPort}`
  const { origin, 'content-length': length, 'transfer-encoding': encoding } = req.headers
  if (req.headersDistinct.host?.length !== 1 || req.headers.host !== host) {
    return fail(400, 'invalid_host', 'Usa la dirección local 127.0.0.1.')
  }
  if (origin !== undefined && (req.headersDistinct.origin?.length !== 1 || origin !== `http://${host}`)) {
    return fail(403, 'invalid_origin', 'Origen no autorizado.')
  }

  const plans = /^\/domain-api\/v1\/plans(?:\/|$)/.test(pathname)
  const planMethods = pathname === '/domain-api/v1/plans' ? ['GET', 'POST']
    : pathname === '/domain-api/v1/plans/compare' ? ['POST'] : ['GET']
  const planWrite = plans && planMethods.includes('POST')
  if (plans && !planMethods.includes(req.method)) {
    res.setHeader('Allow', planMethods.join(', '))
    return fail(405, 'method_not_allowed', 'Método no permitido.')
  }
  const observed = /^\/domain-api\/v1\/observed-routes(?:\/|$)/.test(pathname)
  const observedCollection = pathname === '/domain-api/v1/observed-routes'
  const observedDetail = /^\/domain-api\/v1\/observed-routes\/[0-9a-f-]{36}$/.test(pathname)
  const observedMethods = observedCollection ? ['GET', 'POST'] : observedDetail ? ['GET', 'DELETE'] : []
  if (observed && !observedMethods.includes(req.method)) {
    res.setHeader('Allow', observedMethods.join(', '))
    return fail(405, 'method_not_allowed', 'M?todo no permitido.')
  }
  const observedUpload = observedCollection && req.method === 'POST'
  const contentEncoding = req.headers['content-encoding']?.toLowerCase()
  if (observedUpload && (req.headersDistinct['content-encoding']?.length > 1 ||
    (contentEncoding !== undefined && !['identity', 'gzip'].includes(contentEncoding)))) {
    return fail(415, 'unsupported_encoding', 'Codificaci?n no admitida.')
  }
  const write = domain && (req.method === 'POST' || req.method === 'PUT')
  if (req.method !== 'GET' && !write && !(observedDetail && req.method === 'DELETE')) {
    res.setHeader('Allow', domain ? 'GET, POST, PUT' : 'GET')
    return fail(405, 'method_not_allowed', 'Método no permitido.')
  }
  if (encoding || (write ? !length || !/^\d+$/.test(length) : length && length !== '0')) {
    return fail(400, 'invalid_length', 'Longitud de solicitud inválida.')
  }
  const territory = /^\/domain-api\/v1\/(zones|routes)(\/|$)/.test(pathname)
  const limit = observedUpload ? (contentEncoding === 'gzip' ? 768 * 1024 : 3 * 1024 * 1024)
    : territory ? 128 * 1024 : planWrite ? 32 * 1024 : 4096
  if (write && Number(length) > limit) {
    return fail(413, 'payload_too_large', 'La solicitud supera el límite de tamaño.')
  }

  const port = domain ? 8001 : 8000
  const headers = Object.fromEntries(
    ['accept', 'accept-encoding', 'content-type', 'content-length'].flatMap((name) =>
      req.headers[name] === undefined ? [] : [[name, req.headers[name]]]),
  )
  if (observedUpload && contentEncoding) headers['content-encoding'] = contentEncoding
  if (origin !== undefined) headers.origin = `http://127.0.0.1:${port}`
  const serviceError = () => fail(503, 'service_unavailable', domain
    ? 'El servicio ganadero y territorial no está disponible.'
    : 'El servicio meteorológico no está disponible.')
  const upstream = request({
    hostname: '127.0.0.1', port, method: req.method, headers,
    path: domain ? path.replace(/^\/domain-api\//, '/api/') : path,
  }, (reply) => {
    for (const name of ['content-type', 'content-length', 'content-encoding', 'cache-control', 'vary', 'allow', 'location']) {
      const value = reply.headers[name]
      if (value !== undefined) res.setHeader(name, domain && name === 'location' && typeof value === 'string'
        ? value.replace(/^\/api\/v1\//, '/domain-api/v1/') : value)
    }
    res.statusCode = reply.statusCode ?? 502
    reply.on('error', () => res.destroy())
    reply.pipe(res)
  })
  const timer = setTimeout(() => upstream.destroy(new Error('timeout')), observedUpload ? 240_000 : 6500)
  upstream.on('error', serviceError)
  res.on('close', () => { clearTimeout(timer); upstream.destroy() })
  req.on('error', () => upstream.destroy())
  req.on('aborted', () => upstream.destroy())
  req.pipe(upstream)
}

export function localApiProxy() {
  return {
    name: 'pastoreo-local-api',
    configureServer(server) { server.middlewares.use(proxy) },
    configurePreviewServer(server) { server.middlewares.use(proxy) },
  }
}
