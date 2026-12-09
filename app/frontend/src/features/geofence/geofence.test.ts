import { describe, expect, it } from 'vitest'
import type { Polygon } from '../herds/geometry'
import { position, type Position } from '../mobility/position'
import { boundary, validPolygon } from './geometry'
import { initial, interrupt, observe } from './state'

const ring = (x: number, y: number, size: number): Polygon['coordinates'][number] =>
  [[x, y], [x + size, y], [x + size, y + size], [x, y + size], [x, y]]
const polygon: Polygon = { type: 'Polygon', coordinates: [ring(0, 0, .01)] }
const fix = (x: number, t: number, accuracy = 3, y = .005): Position => ({
  schema: 1, id: String(t), source: 'device_geolocation', coordinates: [x, y], acquiredAt: t, receivedAt: t,
  accuracy, altitude: null, altitudeAccuracy: null, speed: null, heading: null, quality: 'usable',
})

describe('Polygon geofencing', () => {
  it('prepares and evaluates the contractual limit of 2,000 positions including closure', () => {
    const edge: Polygon['coordinates'][number] = Array.from({ length: 1999 }, (_, index) => {
      const angle = index / 1999 * 2 * Math.PI
      return [.01 * Math.cos(angle), .01 * Math.sin(angle)]
    })
    const shape: Polygon = { type: 'Polygon', coordinates: [[...edge, edge[0]!]] }
    expect(validPolygon(shape)).toBe(true)
    expect(boundary([0, 0], shape).side).toBe('inside')
    expect(boundary([.02, 0], shape).side).toBe('outside')
    expect(boundary(edge[0]!, shape).side).toBe('boundary')
    expect(validPolygon({ ...shape, coordinates: [[...edge, [.01, -.00001], edge[0]!]] })).toBe(false)
  })

  it('matches GEOS membership for a concave shell and a hole, either orientation', () => {
    const concave: Polygon = { type: 'Polygon', coordinates: [
      [[0, 0], [.01, 0], [.01, .01], [.005, .005], [0, .01], [0, 0]],
      ring(.001, .001, .002).reverse(),
    ] }
    expect(validPolygon(concave)).toBe(true)
    expect([[.005, .002], [.005, .009], [.002, .002], [0, 0], [.001, .002]]
      .map(([x, y]) => boundary([x, y], concave).side))
      .toEqual(['inside', 'outside', 'outside', 'boundary', 'boundary'])
    expect(boundary([.002, .002], concave).metres).toBeCloseTo(111.195, 2)
  })

  it('rejects open, self-crossing and incompatible holes', () => {
    const invalid = [
      { ...polygon, coordinates: [ring(0, 0, .01).slice(0, -1)] },
      { ...polygon, coordinates: [[[0, 0], [1, 1], [1, 0], [0, 1], [0, 0]]] },
      { ...polygon, coordinates: [ring(0, 0, .01), ring(.009, .009, .002)] },
      { ...polygon, coordinates: [ring(0, 0, .01), ring(.001, .001, .004), ring(.002, .002, .001)] },
      { ...polygon, coordinates: [ring(0, 0, .01), ring(0, 0, .001)] },
      { type: 'MultiPolygon', coordinates: [] }, undefined,
    ]
    invalid.forEach(value => expect(validPolygon(value)).toBe(false))
  })

  it('measures short segments and accepts coordinate limits', () => {
    const short: Polygon = { type: 'Polygon', coordinates: [ring(179.999, 89.999, .001)] }
    expect(validPolygon(short)).toBe(true)
    expect(boundary([180, 90], short).side).toBe('boundary')
    expect(boundary([.005, -.00001], polygon).metres).toBeCloseTo(1.112, 2)
    expect(boundary([-0.00001, -.00001], polygon).metres).toBeCloseTo(1.573, 2)
  })

  it('requires a stable crossing, independent of variable accuracy and irregular intervals', () => {
    let [state, events] = observe(initial, polygon, fix(.0003, 1000))
    expect(events).toEqual([])
    expect(state.status).toBe('inside')
    ;[state] = observe(state, polygon, fix(-.0001, 6000, 20))
    expect(state.status).toBe('indeterminate')
    ;[state] = observe(state, polygon, fix(-.0001, 11_000))
    expect(state.status).toBe('exitPending')
    expect(observe(state, polygon, fix(-.0001, 11_000))[0]).toBe(state)
    expect(observe(state, polygon, fix(-.0001, 9000))[0]).toBe(state)
    ;[state] = observe(state, polygon, fix(-.0002, 18_000))
    ;[state, events] = observe(state, polygon, fix(-.0003, 26_000), 'session')
    expect(events).toMatchObject([{ type: 'exit', before: 'inside', after: 'outside',
      evidence: [{ acquiredAt: 11_000 }, { acquiredAt: 18_000 }, { acquiredAt: 26_000, sessionId: 'session' }] }])
    expect(observe(state, polygon, fix(-.0003, 31_000))[1]).toEqual([])
    for (const time of [36_000, 41_000, 46_000]) {
      ;[state, events] = observe(state, polygon, fix(.0002, time))
    }
    expect(events.map(event => event.type)).toEqual(['entry'])
  })

  it('resets candidates on stale fixes, loss of signal, gaps and jumps', () => {
    const [inside] = observe(initial, polygon, fix(.0002, 1000))
    const [pending] = observe(inside, polygon, fix(-.0002, 6000))
    const stale = { ...fix(-.0002, 11_000), quality: 'stale' as const }
    expect(observe(pending, polygon, stale)[0].candidate).toBeUndefined()
    const late = position({ timestamp: 1000, coords: { ...fix(0, 1000), longitude: 0, latitude: 0, toJSON() {} }, toJSON() {} }, 31_001)
    expect(late?.quality).toBe('stale')
    expect(observe(interrupt(pending, 'signal'), polygon, fix(-.0002, 20_000))[1].map(event => event.type))
      .toEqual(['recovered', 'changed'])
    expect(observe(pending, polygon, fix(-.0002, 80_000))[1].map(event => event.type))
      .toEqual(['gap', 'recovered', 'changed'])
    expect(observe(inside, polygon, fix(-.01, 6000))[1].map(event => event.type))
      .toEqual(['gap', 'recovered', 'changed'])
  })

  it('keeps overlapping and adjacent boundaries independent', () => {
    const overlap: Polygon = { type: 'Polygon', coordinates: [ring(.005, 0, .01)] }
    const adjacent: Polygon = { type: 'Polygon', coordinates: [ring(.01, 0, .01)] }
    expect([polygon, overlap, adjacent].map(shape => observe(initial, shape, fix(.007, 1000))[0].status))
      .toEqual(['inside', 'inside', 'outside'])
    expect([polygon, adjacent].map(shape => observe(initial, shape, fix(.01, 1000))[0].status))
      .toEqual(['indeterminate', 'indeterminate'])
  })
})
