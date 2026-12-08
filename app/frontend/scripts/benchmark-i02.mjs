import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { writeFile } from 'node:fs/promises'
import { resolve } from 'node:path'

const origin = 'http://127.0.0.1:' + (process.env.I02_PORT ?? '5173')
const measurements = {}
async function call(label, path, body, method = 'POST') {
  const started = performance.now()
  const response = await fetch(origin + '/domain-api/v1/' + path, {
    method: body ? method : 'GET', headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(8000),
  })
  const raw = await response.text()
  assert.ok(response.ok, raw)
  ;(measurements[label] ??= []).push({ ms: performance.now() - started, bytes: Buffer.byteLength(raw) })
  return JSON.parse(raw)
}
const edit = (base_version, changes) => ({ operation_id: randomUUID(), base_version, changes })
const geometry = (positions) => {
  const ring = Array.from({ length: positions - 1 }, (_, i) => {
    const angle = 2 * Math.PI * i / (positions - 1)
    return [-77.5 + .032 * Math.cos(angle), -9.2 + .03 * Math.sin(angle)]
  })
  return { type: 'Polygon', coordinates: [[...ring, ring[0]]] }
}
for (let i = 0; i < 5; i++) {
  const { id } = await call('alta rebaño', 'herds', { id: randomUUID(), name: 'Rebaño benchmark' })
  const path = 'herds/' + id
  await call('listado rebaños', 'herds?limit=20')
  await call('detalle rebaño', path)
  await call('editar rebaño', path, edit(1, { name: 'Rebaño editado' }), 'PUT')
  await call('conteo', path + '/records', { id: randomUUID(), kind: 'count', head_count: 15, base_version: 2, observed_at: '2026-12-08T12:30:00Z' })
  await call('observación', path + '/records', { id: randomUUID(), kind: 'observation', text: 'Sintética', observed_at: '2026-12-08T12:30:00Z' })
  await call('historial', path + '/records')
  await call('archivo', path, edit(3, { archived: true }), 'PUT')
  for (const positions of [5, 100, 2000]) {
    const zone = await call('alta pastura ' + positions, 'zones', { id: randomUUID(), name: 'Pastura sintética', geometry: geometry(positions) })
    const target = 'zones/' + zone.id
    await call('detalle pastura ' + positions, target)
    await call('editar pastura ' + positions, target, edit(zone.version, { name: 'Pastura editada', geometry: geometry(positions) }), 'PUT')
  }
  const route = await call('alta recorrido', 'routes', { id: randomUUID(), name: 'Recorrido sintético',
    geometry: { type: 'LineString', coordinates: [[-77.5, -9.2], [-77.48, -9.1]] } })
  await call('editar recorrido', 'routes/' + route.id, edit(route.version, { name: 'Recorrido editado' }), 'PUT')
  await call('listado pasturas', 'zones?limit=20')
}
const summary = Object.fromEntries(Object.entries(measurements).map(([label, samples]) => {
  const ordered = samples.map(({ ms }) => ms).sort((a, b) => a - b)
  return [label, { n: samples.length, medianMs: +ordered[2].toFixed(2), maxMs: +ordered.at(-1).toFixed(2),
    minBytes: Math.min(...samples.map(({ bytes }) => bytes)), maxBytes: Math.max(...samples.map(({ bytes }) => bytes)) }]
}))
console.table(summary)
await writeFile(resolve(process.env.I02_BENCHMARK ?? '../../.local-runs/benchmark-develop.json'), JSON.stringify({ origin, summary, measurements }, null, 2))
