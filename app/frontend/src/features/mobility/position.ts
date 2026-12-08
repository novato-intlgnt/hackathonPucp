export const positionOptions = { enableHighAccuracy: true, maximumAge: 0, timeout: 20_000 }
export const gapMs = 60_000
export const pointLimit = 6000
export const sessionLimit = 20

export type Position = {
  schema: 1
  id: string
  source: 'device_geolocation'
  coordinates: [number, number]
  acquiredAt: number
  receivedAt: number
  accuracy: number
  altitude: number | null
  altitudeAccuracy: number | null
  speed: number | null
  heading: number | null
  quality: 'usable' | 'stale' | 'uncertain'
}

export type Sample = Position & { sessionId: string; segment: number }

export function position({ coords, timestamp }: GeolocationPosition, receivedAt = Date.now()): Position | undefined {
  const { latitude, longitude, accuracy, altitude, altitudeAccuracy, speed, heading } = coords
  const optional = (value: number | null, min: number, max = Infinity) =>
    value === null || (Number.isFinite(value) && value >= min && value < max)
  if (![latitude, longitude, timestamp, accuracy, receivedAt].every(Number.isFinite) ||
    Math.abs(latitude) > 90 || Math.abs(longitude) > 180 || accuracy < 0 || timestamp <= 0 ||
    timestamp > receivedAt + 5000 || !optional(altitude, -Infinity) || !optional(altitudeAccuracy, 0) ||
    !optional(speed, 0) || !optional(heading, 0, 360)) return
  return {
    schema: 1, id: crypto.randomUUID(), source: 'device_geolocation', coordinates: [longitude, latitude],
    acquiredAt: timestamp, receivedAt, accuracy, altitude, altitudeAccuracy, speed, heading,
    quality: receivedAt - timestamp > 30_000 ? 'stale' : accuracy > 50 ? 'uncertain' : 'usable',
  }
}

export function mapPoint([longitude, latitude]: Position['coordinates']): [number, number] {
  return [latitude, longitude]
}

export function distance(a: Position, b: Position) {
  const radians = Math.PI / 180
  const [lonA, latA] = a.coordinates.map(value => value * radians)
  const [lonB, latB] = b.coordinates.map(value => value * radians)
  const arc = Math.sin((latB - latA) / 2) ** 2 +
    Math.cos(latA) * Math.cos(latB) * Math.sin((lonB - lonA) / 2) ** 2
  return 2 * 6_371_000 * Math.asin(Math.sqrt(Math.min(1, arc)))
}

export function sampleSegment(point: Position, previous: Sample | undefined, segment: number) {
  if (point.quality !== 'usable') return
  if (!previous || previous.segment !== segment) return segment
  const elapsed = point.acquiredAt - previous.acquiredAt
  if (elapsed < 5000) return
  const metres = distance(previous, point)
  return elapsed > gapMs || metres > elapsed / 1000 * 12 + point.accuracy + previous.accuracy
    ? segment + 1 : segment
}

export function trace(samples: Sample[]) {
  const segments: Position['coordinates'][][] = []
  let metres = 0
  let observedMs = 0
  let previous: Sample | undefined
  for (const sample of samples) {
    if (previous?.segment === sample.segment) {
      segments.at(-1)!.push(sample.coordinates)
      metres += distance(previous, sample)
      observedMs += sample.acquiredAt - previous.acquiredAt
    } else segments.push([sample.coordinates])
    previous = sample
  }
  return { geometry: { type: 'MultiLineString' as const, coordinates: segments.filter(line => line.length > 1) },
    segments, metres, observedMs }
}
