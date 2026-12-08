import { describe, expect, it } from 'vitest'
import { distance, mapPoint, position, sampleSegment, trace, type Position, type Sample } from './position'

const time = 1_800_000_000_000
const fix = (changes: Partial<GeolocationCoordinates> = {}, timestamp = time) => ({
  timestamp,
  coords: { longitude: -75, latitude: -12, accuracy: 10, altitude: null, altitudeAccuracy: null,
    speed: 0, heading: 0, ...changes },
}) as GeolocationPosition
const sample = (point: Position, segment = 0): Sample => ({ ...point, segment, sessionId: 'session' })

describe('movilidad local', () => {
  it('valida WGS84, tiempo y valores opcionales sin perder ceros', () => {
    const point = position(fix(), time)!
    expect(point.coordinates).toEqual([-75, -12])
    expect(mapPoint(point.coordinates)).toEqual([-12, -75])
    expect(point).toMatchObject({ altitude: null, speed: 0, heading: 0 })
    for (const coords of [{ latitude: 91 }, { longitude: Infinity }, { accuracy: -1 }, { speed: -1 }, { heading: 360 }]) {
      expect(position(fix(coords), time)).toBeUndefined()
    }
    expect(position(fix({}, time + 6_000), time)).toBeUndefined()
    expect(position(fix({ accuracy: 51 }), time)?.quality).toBe('uncertain')
    expect(position(fix({}, time - 31_000), time)?.quality).toBe('stale')
  })

  it('preserva discontinuidades y estima distancia en metros', () => {
    const a = sample(position(fix({ latitude: 0, longitude: 179.999 }), time)!)
    const b = sample(position(fix({ latitude: 0, longitude: -179.999 }, time + 20_000), time + 20_000)!)
    const c = sample(position(fix({}, time + 26_000), time + 26_000)!, 1)
    // Two thousandths of a degree at the equator, WGS84, is approximately 222.64 m.
    expect(Math.abs(distance(a, b) - 222.64)).toBeLessThan(.5)
    expect(sampleSegment(a, a, 0)).toBeUndefined()
    expect(sampleSegment(b, a, 0)).toBe(0)
    expect(sampleSegment(c, b, 0)).toBe(1)
    expect(sampleSegment({ ...b, acquiredAt: time + 61_000 }, a, 0)).toBe(1)
    const result = trace([a, b, c])
    expect(result.metres).toBe(distance(a, b))
    expect(result.observedMs).toBe(20_000)
    expect(result.segments).toEqual([[a.coordinates, b.coordinates], [c.coordinates]])
    expect(result.geometry.coordinates).toEqual([[a.coordinates, b.coordinates]])
  })
})
