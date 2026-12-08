import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { request } from 'node:http'

const port = Number(process.env.I02_PORT ?? 5173)
const origin = `http://127.0.0.1:${port}`
const call = (path, method = 'GET', body, headers = {}) => new Promise((resolve, reject) => {
  const json = body === undefined ? undefined : JSON.stringify(body)
  const req = request(origin + path, {
    method, headers: { ...(json ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(json) } : {}), ...headers },
  }, (res) => {
    const chunks = []
    res.on('data', (chunk) => chunks.push(chunk))
    res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body: res.headers['content-type']?.includes('application/json') ? JSON.parse(Buffer.concat(chunks)) : Buffer.concat(chunks).toString() }))
    res.on('error', reject)
  })
  req.on('error', reject)
  req.end(json)
})

assert.ok([400, 403].includes((await call('/api/v1/forecasts', 'GET', undefined, { Host: 'example.test' })).status))
assert.equal((await call('/domain-api/v1/herds', 'GET', undefined, { Origin: 'http://example.test' })).status, 403)
assert.equal((await call('/domain-api/v1/herds', 'DELETE')).status, 405)
assert.equal((await call('/domain-api/v1/herds', 'POST', { name: 'a'.repeat(4096) })).status, 413)

const base = '/domain-api/v1/herds'
const body = { id: randomUUID(), name: 'I02 · prueba sintética', head_count: 0 }
const detail = base + '/' + body.id
const created = await call(base, 'POST', body, { Origin: origin })
assert.equal(created.status, 201)
assert.equal(created.headers.location, detail)
assert.equal(created.headers['cache-control'], 'no-store')
assert.match(created.headers['content-type'], /application\/json/)
const edit = { operation_id: randomUUID(), base_version: 1, changes: { name: 'I02 · edición sintética' } }
assert.equal((await call(detail, 'PUT', edit)).status, 200)
const replay = await call(base, 'POST', body)
assert.equal(replay.status, 200)
assert.equal(replay.body.version, 1)
assert.equal((await call(detail)).body.version, 2)
assert.equal((await call(detail, 'PUT', { ...edit, operation_id: randomUUID() })).body.code, 'revision_conflict')
assert.equal((await call(base + '/' + randomUUID())).status, 404)
assert.equal((await call(base + '/invalid')).status, 422)
assert.equal((await call('/api/v1/forecasts?domain=cordillera-blanca&mode=historical')).status, 200)
assert.equal((await call('/api/v1/forecasts?domain=cordillera-blanca&mode=live')).status, 503)
console.log('Proxy I02: límites, estados HTTP, replay y recibos verificados.')
