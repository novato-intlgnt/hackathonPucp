import type { Polygon } from '../herds/geometry'
import type { Position } from '../mobility/position'

export function accuracyRing(point: Position): Polygon {
  const radians = Math.PI / 180
  const [lon, lat] = point.coordinates.map(value => value * radians)
  const angle = point.accuracy / 6_371_000
  const ring: Position['coordinates'][] = Array.from({ length: 32 }, (_, i) => {
    const bearing = i * Math.PI / 16
    const y = Math.asin(Math.sin(lat) * Math.cos(angle) + Math.cos(lat) * Math.sin(angle) * Math.cos(bearing))
    const x = lon + Math.atan2(Math.sin(bearing) * Math.sin(angle) * Math.cos(lat), Math.cos(angle) - Math.sin(lat) * Math.sin(y))
    return [x / radians, y / radians]
  })
  return { type: 'Polygon', coordinates: [[...ring, ring[0]]] }
}
