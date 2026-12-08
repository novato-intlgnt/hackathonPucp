import type { Fields } from '../../api/contracts'

const localDate = new Intl.DateTimeFormat('es-PE', {
  timeZone: 'America/Lima', dateStyle: 'long', timeStyle: 'short',
})
const localSelection = new Intl.DateTimeFormat('es-PE', {
  timeZone: 'America/Lima', year: 'numeric', month: 'short', day: 'numeric',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
})
const number = new Intl.NumberFormat('es-PE', { maximumFractionDigits: 1 })

export function limaDate(utc: string, compact = false) {
  const date = new Date(utc)
  return Number.isFinite(date.getTime()) ? (compact ? localSelection : localDate).format(date) : 'Hora sin confirmar'
}

export function windDirection(u: number, v: number) {
  if (!Number.isFinite(u) || !Number.isFinite(v) || (u === 0 && v === 0)) return null
  return Math.round((Math.atan2(-u, -v) * 180 / Math.PI + 360) % 360) % 360
}

export function displayMetrics(fields: Fields) {
  const { RH, T, U, V } = fields
  if (![RH, T, U, V].every(Number.isFinite) || RH < 0 || RH > 100 || T < 0) return null
  return { temperature: number.format(T - 273.15), humidity: number.format(RH), wind: number.format(Math.hypot(U, V)) }
}
