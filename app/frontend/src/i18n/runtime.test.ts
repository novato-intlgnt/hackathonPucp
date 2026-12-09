import { describe, expect, it } from 'vitest'
import { documentLanguage, errorText, limaFormatter, message, pendingCount, preference, translator } from './runtime'
import { es } from './es-PE'

describe('localización', () => {
  it('presenta una validación existente en el idioma activo y conserva los parámetros', () => {
    const error = message('planning.validation.limit', { index: 2 })
    expect(errorText(error, translator('quz-PE'))).toBe(error.message)
    expect(errorText(error, translator('es-XA'))).toMatch(/^［.* 2\./)
  })
  it('conserva el idioma del texto de fallback y rechaza preferencias antiguas', () => {
    expect(preference('quz-PE')).toBe('quz-PE')
    expect(preference('quy-PE')).toBe('es-PE')
    expect(preference(null)).toBe('es-PE')
    expect(preference('es-XA')).toBe('es-PE')
    expect(preference('es-XA', true)).toBe('es-XA')
    expect(documentLanguage()).toBe('es-PE')
    expect(translator('quz-PE')('offline.update')).toBe(translator('es-PE')('offline.update'))
    expect(translator('es-PE')('unknown' as 'navigation.home')).toBe('Texto no disponible')
  })
  it('expande sin modificar los valores interpolados', () => {
    const t = translator('es-XA')
    expect(t('navigation.home')).toBe('［IIniiciioo］')
    expect(t('sync.pendingOne', { count: '<123>' })).toContain('<123>')
    expect(t('weather.selectedHour', { date: '02/07/2024 07:00' })).toContain('02/07/2024 07:00')
    expect(t('weather.historicalDetail', { resolution: '12,5' })).toContain('12,5 km')
    expect(t('geofence.prepare', { name: 'Ñawi 23' })).toContain('Ñawi 23')
  })
  it('mantiene el fallback español y un recurso de diagnóstico para cada clave', () => {
    for (const key of Object.keys(es) as (keyof typeof es)[]) {
      const values = Object.fromEntries(
        [...es[key].matchAll(/\{(\w+)\}/g)].map(([, name]) => [name, '〈dato〉']),
      ) as NonNullable<Parameters<ReturnType<typeof translator>>[1]>
      const spanish = translator('es-PE')(key, values)
      expect(translator('quz-PE')(key, values)).toBe(spanish)
      expect(translator('es-XA')(key, values)).toMatch(/^［.+］$/)
    }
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
