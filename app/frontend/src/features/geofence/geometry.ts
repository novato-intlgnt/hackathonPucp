import type { LonLat } from '../../api/contracts'
import { intersects, onSegment, same, type Polygon } from '../herds/geometry'

function inside(point: LonLat, ring: LonLat[]) {
  let result = false
  for (let i = 1; i < ring.length; i++) {
    const [ax, ay] = ring[i - 1]
    const [bx, by] = ring[i]
    if ((ay > point[1]) !== (by > point[1])
      && point[0] < ax + (bx - ax) * (point[1] - ay) / (by - ay)) result = !result
  }
  return result
}

export function validPolygon(value: unknown): value is Polygon {
  const polygon = value as Polygon | null
  if (polygon?.type !== 'Polygon' || !Array.isArray(polygon.coordinates)) return false
  const rings = polygon.coordinates
  if (!rings.length || rings.length > 16) return false
  let total = 0
  for (const ring of rings) {
    if (!Array.isArray(ring) || ring.length < 4 || (total += ring.length) > 2000) return false
    if (!ring.every(p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite)
      && Math.abs(p[0]) <= 180 && Math.abs(p[1]) <= 90)) return false
    const n = ring.length - 1
    if (!same(ring[0], ring[n])) return false
    let area = 0
    for (let i = 0; i < n; i++) {
      const a = ring[i], b = ring[i + 1], previous = ring[(i + n - 1) % n]
      if (same(a, b) || Math.abs(a[0] - b[0]) >= 180
        || onSegment(previous, a, b) || onSegment(a, b, previous)) return false
      area += (a[0] - ring[0][0]) * (b[1] - ring[0][1]) - (b[0] - ring[0][0]) * (a[1] - ring[0][1])
      for (let j = i + 2; j < n; j++) {
        if ((i !== 0 || j !== n - 1) && intersects(a, b, ring[j], ring[j + 1])) return false
      }
    }
    if (!area) return false
  }
  for (let i = 1; i < rings.length; i++) {
    const hole = rings[i]
    if (!inside(hole[0], rings[0])) return false
    for (let j = 0; j < i; j++) {
      const other = rings[j]
      if (j && (inside(hole[0], other) || inside(other[0], hole))) return false
      for (let a = 1; a < hole.length; a++) {
        for (let b = 1; b < other.length; b++) {
          if (intersects(hole[a - 1], hole[a], other[b - 1], other[b])) return false
        }
      }
    }
  }
  return true
}

export type Side = 'inside' | 'outside'
export function membership(point: LonLat, polygon: Polygon): Side | 'boundary' {
  for (const ring of polygon.coordinates) {
    for (let i = 1; i < ring.length; i++) {
      if (onSegment(ring[i - 1], ring[i], point)) return 'boundary'
    }
  }
  return inside(point, polygon.coordinates[0])
    && !polygon.coordinates.slice(1).some(ring => inside(point, ring)) ? 'inside' : 'outside'
}

export function distanceToBoundary(point: LonLat, polygon: Polygon) {
  const metresPerDegree = Math.PI * 6_371_000 / 180
  const longitudeScale = metresPerDegree * Math.cos(point[1] * Math.PI / 180)
  let minimum = Infinity
  for (const ring of polygon.coordinates) {
    for (let i = 1; i < ring.length; i++) {
      const a = ring[i - 1], b = ring[i]
      const x = (a[0] - point[0]) * longitudeScale, y = (a[1] - point[1]) * metresPerDegree
      const dx = (b[0] - a[0]) * longitudeScale, dy = (b[1] - a[1]) * metresPerDegree
      const t = Math.max(0, Math.min(1, -(x * dx + y * dy) / (dx * dx + dy * dy)))
      minimum = Math.min(minimum, (x + t * dx) ** 2 + (y + t * dy) ** 2)
    }
  }
  return Math.sqrt(minimum)
}

export function boundary(point: LonLat, polygon: Polygon) {
  const side = membership(point, polygon)
  return { side, metres: side === 'boundary' ? 0 : distanceToBoundary(point, polygon) }
}
