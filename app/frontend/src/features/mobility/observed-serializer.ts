import type { Sample } from './position'
import type { Session } from './storage'

type Reference = { id: string; version: string }
export type ObservedConsent = {
  consent: true
  herd?: Reference
  zone?: Reference
}

export const observedSerializerVersion = 1

export function serializeObservedV1(session: Session, samples: Sample[], selection: ObservedConsent) {
  if (session.state !== 'saved' || session.finishedAt === undefined || !samples.length || samples.length > 6000 || selection.consent !== true) {
    throw new Error('Guarda un recorrido con posiciones y confirma el consentimiento.')
  }
  const segments: { id: string; positions: ReturnType<typeof observedPosition>[] }[] = []
  let previous: Sample | undefined
  for (const sample of samples) {
    if (sample.sessionId !== session.sessionId || (previous &&
      (Math.trunc(sample.acquiredAt) <= Math.trunc(previous.acquiredAt) || sample.receivedAt < previous.receivedAt || sample.segment < previous.segment))) {
      throw new Error('Revisa el orden y la identidad de las posiciones del recorrido.')
    }
    // The first position provides a stable UUID in the separate segment namespace.
    if (previous?.segment !== sample.segment) segments.push({ id: sample.id, positions: [] })
    segments.at(-1)!.positions.push(observedPosition(sample))
    previous = sample
  }
  const reference = (value?: Reference) => value && { id: value.id, version: value.version }
  return JSON.stringify({
    id: session.sessionId, schema_version: 1, quality_version: 1, source: 'device_geolocation',
    consent: selection.consent, started_at: utc(session.startedAt), ended_at: utc(session.finishedAt),
    segments, herd: reference(selection.herd), zone: reference(selection.zone),
  })
}

const utc = (value: number) => new Date(value).toISOString()

function observedPosition(sample: Sample) {
  return {
    id: sample.id, coordinates: sample.coordinates, acquired_at: utc(sample.acquiredAt),
    received_at: utc(sample.receivedAt), accuracy: sample.accuracy, altitude: sample.altitude,
    altitude_accuracy: sample.altitudeAccuracy, speed: sample.speed, heading: sample.heading,
  }
}
