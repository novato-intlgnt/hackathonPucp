import assert from 'node:assert/strict'

const origin = new URL(process.argv[2] ?? 'http://127.0.0.1:5173')
assert.equal(origin.hostname, '127.0.0.1', 'Usa el proxy local de la demo.')
assert.equal(origin.protocol, 'http:')

async function request(path, body) {
  const response = await fetch(new URL(path, origin), {
    method: body ? 'POST' : 'GET',
    headers: body ? { 'Content-Type': 'application/json' } : undefined,
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(8000),
  })
  assert.ok(response.ok, `${response.status} ${path}: ${await response.clone().text()}`)
  return response.json()
}

const replay = await request('/api/v1/forecasts?domain=cordillera-blanca&mode=historical')
const forecast = replay.forecasts[0]
assert.equal(forecast.model, 'M03@1')
assert.equal(forecast.forecast_id, 'dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f')

const herd = await request('/domain-api/v1/herds', {
  id: '56d656e4-3aaa-44bf-b689-af4458fce001', name: 'Demo sintética · Rebaño Ichu', head_count: 24,
})
await request(`/domain-api/v1/herds/${herd.id}/records`, {
  id: '56d656e4-3aaa-44bf-b689-af4458fce002', kind: 'observation',
  observed_at: forecast.hours[0], text: 'Observación ficticia para la demostración.',
})

const [west, south, east, north] = forecast.grid.bbox
const point = (x, y) => [west + (east - west) * x, south + (north - south) * y]
const zones = []
for (const [suffix, name, x] of [['3', 'Ladera', 0.25], ['4', 'Altura', 0.57]]) {
  const ring = [point(x, .42), point(x + .1, .42), point(x + .1, .53), point(x, .53), point(x, .42)]
  zones.push(await request('/domain-api/v1/zones', {
    id: '56d656e4-3aaa-44bf-b689-af4458fce00' + suffix,
    name: 'Demo sintética · Pastura ' + name, geometry: { type: 'Polygon', coordinates: [ring] },
  }))
}

await request('/domain-api/v1/routes', {
  id: '56d656e4-3aaa-44bf-b689-af4458fce005', name: 'Demo sintética · Recorrido manual',
  herd_id: herd.id, zone_id: zones[0].id,
  geometry: { type: 'LineString', coordinates: [point(.27, .45), point(.32, .50)] },
})

console.log(JSON.stringify({
  herd: herd.id, zones: zones.map(zone => zone.id), from: forecast.hours[0], to: forecast.hours[1],
}))
