import { es } from './es-PE'

export type Locale = 'es-PE' | 'quz-PE' | 'es-XA'
export type Message = keyof typeof es

type Placeholders<S extends string> = S extends `${string}{${infer Name}}${infer Tail}`
  ? Name | Placeholders<Tail> : never
type Arguments<K extends Message> = [Placeholders<(typeof es)[K]>] extends [never]
  ? [] : [Record<Placeholders<(typeof es)[K]>, string | number>]

export function translator(locale: Locale) {
  return <K extends Message>(key: K, ...args: Arguments<K>): string => {
    const template = es[key]
    const values: Record<string, string | number> | undefined = args[0]
    const expand = (text: string) => text.replace(/[aeiouáéíóú]/giu, letter => letter + letter)
    const parts = template.split(/(\{\w+\})/g).map(part => part.startsWith('{')
      ? String(values?.[part.slice(1, -1)] ?? '')
      : locale === 'es-XA' ? expand(part) : part)
    return locale === 'es-XA' ? `［${parts.join('')}］` : parts.join('')
  }
}

export function preference(value: string | null): Locale {
  if (value === 'quz-PE' || value === 'es-XA') return value
  return 'es-PE'
}

export function documentLanguage(): 'es-PE' {
  return 'es-PE'
}

export const regionalDate = new Intl.DateTimeFormat('es-PE', {
  dateStyle: 'short', timeStyle: 'short', timeZone: 'America/Lima',
})
export const regionalNumber = new Intl.NumberFormat('es-PE', { maximumFractionDigits: 2 })
