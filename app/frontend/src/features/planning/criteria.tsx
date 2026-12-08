import type { Constraint, Criterion, Metric, Preference } from './contracts'
import type { Draft } from './draft'

export const scopes = { zone: 'Pastura', route: 'Recorrido' } as const
export const metrics: Record<Metric, { label: string; unit: string }> = {
  temperature_c: { label: 'Temperatura', unit: '°C' },
  relative_humidity_pct: { label: 'Humedad relativa', unit: '%' },
  wind_speed_m_s: { label: 'Velocidad del viento', unit: 'm/s' },
}
export const statistics = { min: 'Mínimo', max: 'Máximo', mean: 'Media', std: 'Desviación' }
export const direction = { minimize: 'Preferir valores menores', maximize: 'Preferir valores mayores' }
export const operator = { at_most: 'Como máximo', at_least: 'Como mínimo' }
const initialCriterion: Criterion = { scope: 'zone', metric: 'temperature_c', statistic: 'mean' }

export function criterionLabel({ scope, metric, statistic }: Criterion) {
  return scopes[scope] + ' · ' + metrics[metric].label + ' · ' + statistics[statistic].toLowerCase()
}

function Select<T extends string>({ label, value, choices, update }: {
  label: string; value: T; choices: Record<T, string>; update: (value: T) => void
}) {
  return <label>{label}<select value={value} onChange={(event) => update(event.target.value as T)}>
    {Object.entries<string>(choices).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
  </select></label>
}

function Fields({ value, update }: { value: Criterion; update: (value: Partial<Criterion>) => void }) {
  return <>
    <Select label="Territorio" value={value.scope} choices={scopes} update={(scope) => update({ scope })} />
    <Select label="Indicador" value={value.metric} choices={{
      temperature_c: metrics.temperature_c.label, relative_humidity_pct: metrics.relative_humidity_pct.label,
      wind_speed_m_s: metrics.wind_speed_m_s.label,
    }} update={(metric) => update({ metric })} />
    <Select label="Resumen" value={value.statistic} choices={{ min: statistics.min, max: statistics.max, mean: statistics.mean }}
      update={(statistic) => update({ statistic })} />
  </>
}

export function Preferences({ preferences, change }: { preferences: Preference[]; change: (value: Preference[]) => void }) {
  return <details className="plan-disclosure"><summary>Preferencias opcionales · {preferences.length} de 6</summary>
    <p>Una preferencia indica qué valores quieres priorizar al comparar. Puedes evaluar sin añadir ninguna.</p>
    {preferences.map((value, index) => {
      const update = (fields: Partial<Preference>) => change(preferences.map((item, i) => i === index ? { ...item, ...fields } : item))
      return <fieldset className="plan-criteria" key={index}><legend>Preferencia {index + 1}</legend>
        <Fields value={value} update={update} />
        <Select label="Prioridad" value={value.direction} choices={direction} update={(direction) => update({ direction })} />
        <button type="button" className="button" onClick={() => change(preferences.filter((_, i) => i !== index))}>Quitar preferencia {index + 1}</button>
      </fieldset>
    })}
    <button type="button" className="button" disabled={preferences.length === 6}
      onClick={() => change([...preferences, { ...initialCriterion, direction: 'minimize' }])}>Añadir preferencia</button>
  </details>
}

type Limit = Draft['constraints'][number]
export function Constraints({ constraints, change }: { constraints: Limit[]; change: (value: Limit[]) => void }) {
  return <details className="plan-disclosure"><summary>Límites declarados · {constraints.length} de 6</summary>
    <p>Indica límites que tú quieras aplicar a esta alternativa.</p>
    {constraints.map((value, index) => {
      const update = (fields: Partial<Limit>) => change(constraints.map((item, i) => i === index ? { ...item, ...fields } : item))
      return <fieldset className="plan-criteria" key={index}><legend>Límite {index + 1}</legend>
        <Fields value={value} update={update} />
        <Select<Constraint['operator']> label="Condición" value={value.operator} choices={operator} update={(operator) => update({ operator })} />
        <label>Valor límite ({metrics[value.metric].unit})<input type="number" step="any" min={-1e6} max={1e6} required
          value={value.limit} onChange={(event) => update({ limit: event.target.value })} /></label>
        <button type="button" className="button" onClick={() => change(constraints.filter((_, i) => i !== index))}>Quitar límite {index + 1}</button>
      </fieldset>
    })}
    <button type="button" className="button" disabled={constraints.length === 6}
      onClick={() => change([...constraints, { ...initialCriterion, operator: 'at_most', limit: '' }])}>Añadir límite</button>
  </details>
}
