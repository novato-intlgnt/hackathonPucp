import { expect, it } from 'vitest'
import { serializeObservedV1 } from './observed-serializer'
import type { Session } from './storage'
import type { Sample } from './position'

it('preserves acquisition order, isolated segments, UTC and optional values across serializations', () => {
  const startedAt = Date.UTC(2026, 11, 8, 14)
  const session: Session = {
    schema: 1, sessionId: crypto.randomUUID(), acquiredAt: 0, startedAt, finishedAt: startedAt + 30000,
    changedAt: startedAt + 30000, pausedMs: 10000, state: 'saved', segment: 1,
  }
  const first: Sample = {
    schema: 1, sessionId: session.sessionId, id: crypto.randomUUID(), segment: 0,
    coordinates: [-71.6, -13.5], source: 'device_geolocation', acquiredAt: startedAt + 1000,
    receivedAt: startedAt + 2000, accuracy: 0, altitude: null, altitudeAccuracy: null,
    speed: 0, heading: 0, quality: 'usable',
  }
  const second = {
    ...first, id: crypto.randomUUID(), segment: 1,
    acquiredAt: startedAt + 21000, receivedAt: startedAt + 22000,
  }
  const consent = { consent: true as const }
  const body = serializeObservedV1(session, [first, second], consent)
  expect(serializeObservedV1(session, [first, second], consent)).toBe(body)
  const route = JSON.parse(body)
  expect(route.id).toBe(session.sessionId)
  expect(route.segments.map(({ id }: { id: string }) => id)).toEqual([first.id, second.id])
  expect(route.segments[0].positions[0]).toMatchObject({
    id: first.id, acquired_at: '2026-12-08T14:00:01.000Z', coordinates: first.coordinates,
    accuracy: 0, altitude: null, speed: 0, heading: 0,
  })
  expect(() => serializeObservedV1(session, [second, first], consent)).toThrow()
})
