import { message } from '../../i18n/runtime'
import type { LonLat } from '../../api/contracts'

export type TerritoryKind = 'pastures' | 'routes'
export type Polygon = { type: 'Polygon'; coordinates: LonLat[][] }
type Line = { type: 'LineString'; coordinates: LonLat[] }

export const same = (a: LonLat, b: LonLat) => a[0] === b[0] && a[1] === b[1]
const cross = (a: LonLat, b: LonLat, c: LonLat) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
const between = (a: number, b: number, x: number) => x >= Math.min(a, b) && x <= Math.max(a, b)
export const onSegment = (a: LonLat, b: LonLat, p: LonLat) => cross(a, b, p) === 0
  && between(a[0], b[0], p[0]) && between(a[1], b[1], p[1])

export function intersects(a: LonLat, b: LonLat, c: LonLat, d: LonLat) {
  return onSegment(a, b, c) || onSegment(a, b, d) || onSegment(c, d, a) || onSegment(c, d, b)
    || (cross(a, b, c) * cross(a, b, d) < 0 && cross(c, d, a) * cross(c, d, b) < 0)
}

export function parseGeometry(kind: TerritoryKind, value: string): Polygon | Line {
  const rows = value.trim().split(/\r?\n/)
  if (rows.length > 100) throw message('herds.geometry.rule1')
  const positions = rows.map((row, i): LonLat => {
    const parts = row.split(',').map((part) => part.trim())
    const [lon, lat] = parts.map(Number)
    if (parts.length !== 2 || !parts.every((part) => /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(part))
      || Math.abs(lon) > 180 || Math.abs(lat) > 90) {
      throw message('herds.geometry.coordinate', { index: i + 1 })
    }
    return [lon, lat]
  })
  if (kind === 'pastures' && positions.length > 1 && same(positions[0], positions[positions.length - 1])) positions.pop()
  const minimum = kind === 'pastures' ? 3 : 2
  if (positions.length < minimum) throw message('herds.geometry.minimum', { minimum })
  const ring = kind === 'pastures' ? [...positions, positions[0]] : positions
  for (let i = 0; i < ring.length - 1; i++) {
    if (same(ring[i], ring[i + 1])) throw message('herds.geometry.rule2')
    if (Math.abs(ring[i][0] - ring[i + 1][0]) >= 180) throw message('herds.geometry.rule3')
  }
  if (kind === 'routes') return { type: 'LineString', coordinates: positions }

  // shortcut: planar checks for local rings, use the spatial adapter for definitive topology.
  for (let i = 0; i < positions.length; i++) {
    const previous = positions[(i + positions.length - 1) % positions.length]
    if (onSegment(previous, ring[i], ring[i + 1]) || onSegment(ring[i], ring[i + 1], previous)) {
      throw message('herds.geometry.rule4')
    }
    for (let j = i + 2; j < positions.length; j++) {
      if (i === 0 && j === positions.length - 1) continue
      if (intersects(ring[i], ring[i + 1], ring[j], ring[j + 1])) throw message('herds.geometry.rule5')
    }
  }
  const orientation = positions.reduce((sum, point, i) => sum + cross(positions[0], point, ring[i + 1]), 0)
  if (orientation === 0) throw message('herds.geometry.rule6')
  return { type: 'Polygon', coordinates: [orientation > 0 ? ring : ring.reverse()] }
}
