import { es } from './es-PE'

export type Locale = 'es-PE' | 'quz-PE' | 'es-XA'
export type Message = keyof typeof es

type Placeholders<S extends string> = S extends `${string}{${infer Name}}${infer Tail}`
  ? Name | Placeholders<Tail> : never
type Arguments<K extends Message> = [Placeholders<(typeof es)[K]>] extends [never]
  ? [] : [Record<Placeholders<(typeof es)[K]>, string | number>]

const fixedWords = new Set(['Lima', 'Copernicus', 'Leaflet', 'MapLibre', 'IndexedDB', 'Chromium',
  'WebGL', 'km', 'KiB', 'MiB', 'hPa', 'ha', 'min', 'lat', 'lon'])

function expand(text: string) {
  return text.replace(/[\p{L}\p{N}]+/gu, word =>
    fixedWords.has(word) || /\d|^[A-Z]{2,}$/.test(word)
      ? word
      : word.replace(/[aeiouáéíóú]/giu, letter => letter + letter))
}

export function translator(locale: Locale) {
  return <K extends Message>(key: K, ...args: Arguments<K>): string => {
    const template = es[key]
    if (typeof template !== 'string') return 'Texto no disponible'
    const values: Record<string, string | number> | undefined = args[0]
    const parts = template.split(/(\{\w+\})/g).map(part => part.startsWith('{')
      ? String(values?.[part.slice(1, -1)] ?? '')
      : locale === 'es-XA' ? expand(part) : part)
    return locale === 'es-XA' ? `［${parts.join('')}］` : parts.join('')
  }
}

export function preference(value: string | null, allowPseudo = false): Locale {
  if (value === 'quz-PE' || (allowPseudo && value === 'es-XA')) return value
  return 'es-PE'
}

export function documentLanguage(): 'es-PE' {
  return 'es-PE'
}

export function limaFormatter(options: Omit<Intl.DateTimeFormatOptions, 'timeZone'>) {
  return new Intl.DateTimeFormat('es-PE', { ...options, timeZone: 'America/Lima' })
}

export function peruvianNumber(options: Intl.NumberFormatOptions) {
  return new Intl.NumberFormat('es-PE', options)
}

const plural = new Intl.PluralRules('es-PE')
const integer = peruvianNumber({ maximumFractionDigits: 0 })

export function pendingCount(t: ReturnType<typeof translator>, count: number) {
  return t(plural.select(count) === 'one' ? 'sync.pendingOne' : 'sync.pendingOther', {
    count: integer.format(count),
  })
}

class LocalizedError extends Error {
  constructor(readonly render: (t: ReturnType<typeof translator>) => string) {
    super(render(translator('es-PE')))
  }
}

export function message<K extends Message>(key: K, ...args: Arguments<K>): Error {
  return new LocalizedError(t => t(key, ...args))
}

export function errorText(error: Error, t: ReturnType<typeof translator>): string {
  return error.cause instanceof LocalizedError ? error.cause.render(t)
    : error instanceof LocalizedError ? error.render(t) : error.message
}
