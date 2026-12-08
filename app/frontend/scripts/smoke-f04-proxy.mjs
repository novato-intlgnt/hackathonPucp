import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'

const origin = 'http://127.0.0.1:' + (process.env.F04_PORT ?? '5173')
const domain = '/domain-api/v1/'
const call = (path, method = 'GET', body, encoding = 'identity') => fetch(origin + path, {
  method, signal: AbortSignal.timeout(9000),
  headers: { 'Accept-Encoding': encoding, ...(body === undefined ? {} : { 'Content-Type': 'application/json', Origin: origin }) },
  body: body === undefined ? undefined : typeof body === 'string' ? body : JSON.stringify(body),
})

const catalog = await (await call('/api/v1/forecasts?domain=cordillera-blanca&mode=historical')).json()
const [forecast] = catalog.forecasts
assert.equal(forecast.model, 'M03@1')
const [west, south, east, north] = forecast.grid.bbox
const d = 0.002
const polygon = [[west-d,south-d], [west+d,south-d], [west+d,south+d], [west-d,south+d], [west-d,south-d]]
const create = async (collection, data) => {
  const response = await call(domain + collection, 'POST', { id: randomUUID(), name: 'F04 synthetic', ...data })
  assert.equal(response.status, 201, await response.clone().text())
  const { id, version } = await response.json()
  return { id, version }
}
const herd = await create('herds', { head_count: 0 })
const zone = await create('zones', { geometry: { type: 'Polygon', coordinates: [polygon] } })
const full = await create('zones', { geometry: { type: 'Polygon', coordinates: [[
  [west,south], [east,south], [east,north], [west,north], [west,south],
]] } })
assert.equal(typeof herd.version, 'number')
assert.equal(typeof zone.version, 'string')
const from = forecast.hours[0]
const to = new Date(Date.parse(from) + 23 * 10800000).toISOString().replace('.000Z', 'Z')
const constraints = Array.from({ length: 6 }, () => ({
  scope: 'zone', metric: 'temperature_c', statistic: 'max', operator: 'at_most', limit: 1000,
}))
const alternatives = Array.from({ length: 8 }, () => ({ id: randomUUID(), herd, zone: full, from, to, constraints }))
const body = { id: randomUUID(), snapshot_id: forecast.forecast_id, alternatives }
const requestBytes = Buffer.byteLength(JSON.stringify(body))
assert(requestBytes > 4096 && requestBytes < 32768)
assert.equal((await call(domain + 'plans/compare', 'POST', ' '.repeat(32769))).status, 413)
assert.equal((await call(domain + 'plans/compare', 'PUT', body)).status, 405)
assert.equal((await call(domain + 'plans')).status, 422)
const listPath = domain + 'plans?herd_id=' + herd.id
assert.deepEqual(await (await call(listPath)).json(), { plans: [], next_cursor: null })
assert.equal((await call(domain + 'herds', 'POST', ' '.repeat(4097))).status, 413)
const small = { ...body, id: randomUUID(), alternatives: [{ ...alternatives[0], zone, to: from }] }
const smallStart = performance.now()
const smallResponse = await call(domain + 'plans/compare', 'POST', small)
assert.equal(smallResponse.status, 200)
console.log({ smallRequestBytes: Buffer.byteLength(JSON.stringify(small)),
  smallResponseBytes: Buffer.byteLength(await smallResponse.text()), smallHttpMs: Math.round(performance.now() - smallStart) })
const start = performance.now()
const compared = await call(domain + 'plans/compare', 'POST', body)
assert.equal(compared.status, 200, await compared.clone().text())
const raw = await compared.text()
const compressed = await call(domain + 'plans/compare', 'POST', body, 'gzip')
assert.equal(compressed.status, 200)
assert.equal(compressed.headers.get('content-encoding'), 'gzip')
assert.equal(compressed.headers.get('vary'), 'Accept-Encoding')
assert.equal(compressed.headers.get('cache-control'), 'no-store')
const compressedBytes = Number(compressed.headers.get('content-length'))
assert(compressedBytes > 0 && compressedBytes < Buffer.byteLength(raw))
assert.equal(await compressed.text(), raw)
const disabled = await call(domain + 'plans/compare', 'POST', body, 'gzip;q=0')
assert.equal(disabled.headers.get('content-encoding'), null)
assert.equal(await disabled.text(), raw)
console.log({ compressedBytes })
const result = JSON.parse(raw)
assert.equal(result.results.length, 8)
assert.equal(result.results[0].ticks.length, 24)
assert.equal(result.snapshot.forecast_id, body.snapshot_id)
assert.equal(result.snapshot.snapshot_id, forecast.snapshot_id)
assert.deepEqual(result.request, body)
console.log({ requestBytes, responseBytes: Buffer.byteLength(raw), evaluationHttpMs: Math.round(performance.now() - start) })
const save = { ...body, id: randomUUID(), alternatives: [alternatives[0]] }
const created = await call(domain + 'plans', 'POST', save)
assert.equal(created.status, 201, await created.clone().text())
assert.equal(created.headers.get('location'), domain + 'plans/' + save.id)
assert.equal(created.headers.get('cache-control'), 'no-store')
const receipt = await created.json()
const replay = await call(domain + 'plans', 'POST', save)
assert.equal(replay.status, 200)
assert.deepEqual(await replay.json(), receipt)
assert.equal((await call(domain + 'plans', 'POST', { ...save, alternatives: [alternatives[1]] })).status, 409)
assert.deepEqual(await (await call(domain + 'plans/' + save.id)).json(), receipt)
assert.equal(receipt.snapshot_available, true)
const listing = await call(listPath, 'GET', undefined, 'gzip')
assert.equal(listing.status, 200)
assert.equal(listing.headers.get('cache-control'), 'no-store')
const { plans, next_cursor } = await listing.json()
assert.equal(next_cursor, null)
assert.deepEqual(plans, [{
  id: save.id, herd_id: herd.id, zone_id: full.id, evaluated_at: receipt.evaluated_at, from, to,
  forecast_id: forecast.forecast_id, status: receipt.evaluation.results[0].status, snapshot_available: true,
}])
assert.equal((await call(domain + 'plans/' + body.id)).status, 404)
console.log('Proxy F04: replay, limites, metodos, guardado y recibos verificados.')
