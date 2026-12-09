import { position, positionOptions, type Position } from './position'

type Listener = { fix: (point?: Position, sessionId?: string) => void; error: (error: GeolocationPositionError) => void; sessionId?: string }
const listeners = new Set<Listener>()
let watch: number | undefined

export function subscribePosition(listener: Listener) {
  listeners.add(listener)
  try {
    if (watch === undefined) {
      watch = navigator.geolocation.watchPosition(fix => {
        if (document.hidden) return
        const point = position(fix)
        const sessionId = [...listeners].find(item => item.sessionId)?.sessionId
        for (const item of [...listeners]) item.fix(point, sessionId)
      }, error => {
        for (const item of [...listeners]) item.error(error)
      }, positionOptions)
    }
  } catch (error) {
    listeners.delete(listener)
    throw error
  }
  return () => {
    listeners.delete(listener)
    if (!listeners.size && watch !== undefined) {
      navigator.geolocation.clearWatch(watch)
      watch = undefined
    }
  }
}
