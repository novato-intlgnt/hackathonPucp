import assert from 'node:assert/strict'
import { createServer } from 'vite'

const vite = await createServer({ optimizeDeps: { noDiscovery: true }, server: { middlewareMode: true, hmr: false, watch: null } })
try {
  const { boundary, membership, distanceToBoundary, validPolygon } = await vite.ssrLoadModule('/src/features/geofence/geometry.ts')
  const { initial, observe, transition } = await vite.ssrLoadModule('/src/features/geofence/state.ts')
  const samples = (values, make) => values.map((value, i) => make(value, i))
  const metres = 111194.9266
  const point = (x, y, acquiredAt, accuracy = 3) => ({
    coordinates: [x / metres, y / metres], acquiredAt, accuracy, quality: 'usable', id: String(acquiredAt),
  })
  const square = { type: 'Polygon', coordinates: [[[0, 0], [.01, 0], [.01, .01], [0, .01], [0, 0]]] }
  let seed = 542026
  const random = () => ((seed = (1664525 * seed + 1013904223) >>> 0) / 2 ** 32)
  const paths = Array.from({ length: 24 }, (_, path) => {
    let time = 1000
    return samples(Array(90).fill(0), (_, i) => {
      time += path % 2 ? 5000 + Math.floor(random() * 3000) : 5000
      const inside = i < 30 || i >= 60
      const distance = i === 30 || i === 60 ? 16 : i % 30 < 15 ? 21 + path % 9 : 4 + path % 9
      const noise = (random() * 2 - 1) * (8 + path % 4 * 4)
      const pulse = [21, 22, 51, 52, 81, 82].includes(i) ? -24 : 0
      const x = (inside ? 1 : -1) * (distance + noise + pulse)
      return { truth: inside ? 'entry' : 'exit', fix: point(x, 200 + i * (path % 5), time, 4 + path % 9) }
    })
  })
  const comparison = []
  for (const method of ['A', 'B', 'C', 'D']) {
    const metrics = { method, falseEntries: 0, falseExits: 0, detected: 0, missed: 0, indeterminate: 0, duplicates: 0 }
    const delays = []
    for (const path of paths) {
      let state = initial, known
      const detected = new Set()
      for (const [index, { fix, truth }] of path.entries()) {
        const { side, metres: distance } = boundary(fix.coordinates, square)
        let event
        if (method === 'D') {
          const [next, events] = observe(state, square, fix)
          state = next
          metrics.indeterminate += Number(state.status === 'indeterminate')
          event = events.find(item => item.type === 'entry' || item.type === 'exit')?.type
        } else {
          const threshold = method === 'A' ? 0 : fix.accuracy + (method === 'C' ? 5 : 0)
          if (side === 'boundary' || distance <= threshold) metrics.indeterminate++
          else {
            if (known && known !== side) event = side === 'inside' ? 'entry' : 'exit'
            known = side
          }
        }
        if (!event) continue
        const crossing = Math.floor(index / 30) * 30
        if (!crossing || truth !== event || detected.has(crossing)) {
          if (event === 'entry') metrics.falseEntries++
          else metrics.falseExits++
          if (crossing && truth === event && detected.has(crossing)) metrics.duplicates++
        } else {
          detected.add(crossing)
          delays.push((fix.acquiredAt - path[crossing].fix.acquiredAt) / 1000)
        }
      }
      metrics.detected += detected.size
      metrics.missed += 2 - detected.size
    }
    metrics.delaySeconds = summary(delays)
    metrics.indeterminatePct = +(100 * metrics.indeterminate / (paths.length * paths[0].length)).toFixed(2)
    comparison.push(metrics)
  }
  assert(comparison.at(-1).detected > 0)
  assert(comparison.at(-1).falseExits < comparison[0].falseExits)
  for (const row of comparison) console.log(JSON.stringify(row))

  const workload = (vertices, count, fences) => {
    const polygons = Array.from({ length: fences }, (_, f) => {
      const ring = Array.from({ length: vertices }, (_, i) => {
        const angle = i / vertices * 2 * Math.PI
        return [.002 * Math.cos(angle) + f * .0003, .002 * Math.sin(angle)]
      })
      return { type: 'Polygon', coordinates: [[...ring, ring[0]]] }
    })
    assert(polygons.every(validPolygon))
    const points = Array.from({ length: count }, (_, i) => point(220 + 40 * Math.sin(i / 30), i % 30, 5000 * (i + 1)))
    const geometry = action => () => {
      for (const polygon of polygons) for (const fix of points) action(fix.coordinates, polygon)
    }
    const measured = polygons.map(polygon => points.map(fix => boundary(fix.coordinates, polygon)))
    const transitions = () => {
      for (const metrics of measured) {
        let state = initial
        for (const [index, fix] of points.entries()) [state] = transition(state, fix, () => metrics[index])
      }
    }
    const complete = () => {
      for (const polygon of polygons) {
        let state = initial
        for (const fix of points) [state] = observe(state, polygon, fix)
      }
    }
    geometry(boundary)()
    transitions()
    complete()
    const heap = process.memoryUsage().heapUsed
    return { vertices, count, fences, membershipMs: summary(measure(geometry(membership))),
      distanceMs: summary(measure(geometry(distanceToBoundary))), transitionMs: summary(measure(transitions)),
      geometryMs: summary(measure(geometry(boundary))),
      completeMs: summary(measure(complete)), heapDeltaKiB: Math.round((process.memoryUsage().heapUsed - heap) / 1024) }
  }
  for (const count of [360, 2000, 2880, 5760, 6000]) {
    for (const vertices of count === 2000 ? [20, 100, 500] : [100]) {
      for (const fences of [1, 4]) console.log(JSON.stringify(workload(vertices, count, fences)))
    }
  }
} finally {
  await vite.close()
}

function measure(action) {
  return Array.from({ length: 9 }, () => {
    const start = performance.now()
    action()
    return performance.now() - start
  })
}
function summary(values) {
  const sorted = values.toSorted((a, b) => a - b)
  return [.25, .5, .75, .95].map(q => +sorted[Math.floor((sorted.length - 1) * q)]?.toFixed(2))
}
