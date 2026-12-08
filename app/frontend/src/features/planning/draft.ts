import type { Alternative, Constraint, Preference } from './contracts'

const step = 3 * 60 * 60 * 1000

export function windowTicks(from: string, to: string) {
  const start = Date.parse(from)
  const end = Date.parse(to)
  const aligned = (value: string, time: number) => /^20\d\d-\d\d-\d\dT(?:00|03|06|09|12|15|18|21):00:00Z$/.test(value)
    && Number.isFinite(time) && new Date(time).toISOString().replace('.000Z', 'Z') === value
  if (!aligned(from, start) || !aligned(to, end) || end < start || end - start >= 24 * step) return []
  return Array.from({ length: (end - start) / step + 1 }, (_, index) =>
    new Date(start + index * step).toISOString().replace('.000Z', 'Z'))
}

export type Draft = Omit<Alternative, 'herd' | 'zone' | 'route' | 'constraints'> & {
  herd?: Alternative['herd']
  zone?: Alternative['zone']
  route?: Alternative['route']
  constraints: (Omit<Constraint, 'limit'> & { limit: string })[]
}

export function emptyAlternative(): Draft {
  return { id: crypto.randomUUID(), from: '', to: '', constraints: [] }
}

export function buildAlternatives(drafts: Draft[], preferences: Preference[]) {
  const keys = preferences.map(({ scope, metric, statistic }) => [scope, metric, statistic].join('/'))
  if (new Set(keys).size !== keys.length) throw new Error('Cada preferencia debe combinar un territorio, indicador y resumen distinto.')
  return drafts.map(({ herd, zone, constraints, ...draft }, index): Alternative => {
    const prefix = 'Alternativa ' + (index + 1) + '. '
    if (!herd || !zone) throw new Error(prefix + 'Elige un rebaño y una pastura.')
    if (!windowTicks(draft.from, draft.to).length) throw new Error(prefix + 'Elige una ventana en orden de hasta 24 instantes.')
    const limits = constraints.map(({ limit, ...constraint }) => {
      const value = Number(limit)
      if (!limit.trim() || !Number.isFinite(value) || Math.abs(value) > 1e6) {
        throw new Error(prefix + 'Ingresa un número dentro del límite técnico de ±1 000 000.')
      }
      return { ...constraint, limit: value }
    })
    return { ...draft, herd, zone, ...(limits.length ? { constraints: limits } : {}) }
  })
}
