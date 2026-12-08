import { localTransaction } from '../../app/local-db'
import type { Sample } from './position'

export type Session = {
  schema: 1
  sessionId: string
  acquiredAt: 0
  startedAt: number
  changedAt: number
  finishedAt?: number
  pausedMs: number
  state: 'active' | 'paused' | 'interrupted' | 'finished' | 'saved'
  segment: number
}

export const listSessions = () => localTransaction<Session[]>('mobility', 'readonly', store => store.index('state').getAll())

export const sessionPoints = (id: string) => localTransaction<Sample[]>('mobility', 'readonly',
  store => store.getAll(IDBKeyRange.bound([id, 0], [id, Infinity], true)))

export const getSession = (id: string) => localTransaction<Session | undefined>('mobility', 'readonly', store => store.get([id, 0]))
export const storeSession = (session: Session) => localTransaction('mobility', 'readwrite', store => store.put(session))
export const appendPoint = (point: Sample) => localTransaction('mobility', 'readwrite', store => store.add(point))
export const discardSession = (id: string) => localTransaction('mobility', 'readwrite',
  store => store.delete(IDBKeyRange.bound([id, 0], [id, Infinity])))
