import { describe, expect, it } from 'vitest'
import { documentLanguage, limaFormatter, pendingCount, preference, translator } from './runtime'

describe('localización', () => {
  it('conserva el idioma del texto de fallback y rechaza preferencias antiguas', () => {
    expect(preference('quz-PE')).toBe('quz-PE')
    expect(preference('quy-PE')).toBe('es-PE')
    expect(preference(null)).toBe('es-PE')
    expect(documentLanguage()).toBe('es-PE')
    expect(translator('quz-PE')('offline.update')).toBe(translator('es-PE')('offline.update'))
    expect(translator('es-PE')('unknown' as 'navigation.home')).toBe('Texto no disponible')
  })
  it('expande sin modificar los valores interpolados', () => {
    const t = translator('es-XA')
    expect(t('navigation.home')).toBe('［IIniiciioo］')
    expect(t('sync.pendingOne', { count: '<123>' })).toContain('<123>')
  })
  it('conserva ceros y usa pluralización española para el fallback', () => {
    const t = translator('quz-PE')
    expect(pendingCount(t, 0)).toBe('0 operaciones sin confirmar')
    expect(pendingCount(t, 1)).toBe('1 operación sin confirmar')
    expect(pendingCount(t, 2)).toBe('2 operaciones sin confirmar')
  })
  it('presenta el cambio de día en Lima con instantes UTC intactos', () => {
    const date = limaFormatter({ day: 'numeric', hour: 'numeric', hourCycle: 'h23' })
    const value = (utc: string) => Object.fromEntries(date.formatToParts(new Date(utc)).map(part => [part.type, part.value]))
    expect(value('2025-08-01T04:59:59Z')).toMatchObject({ day: '31', hour: '23' })
    expect(value('2025-08-01T05:00:00Z')).toMatchObject({ day: '1', hour: '00' })
  })
})
