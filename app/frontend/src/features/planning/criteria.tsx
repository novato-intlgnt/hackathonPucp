import { useLocale } from '../../i18n/LocaleProvider'
import type { Message, translator } from '../../i18n/runtime'
import type { Constraint, Criterion, Metric, Preference } from './contracts'
import type { Draft } from './draft'

type ChoiceLabel = Extract<Message, `planning.choice.${string}`>

export const scopes = { zone: 'planning.choice.zone', route: 'planning.choice.route' } as const
export const metrics: Record<Metric, { label: ChoiceLabel; unit: string }> = {
  temperature_c: { label: 'planning.choice.temperature_c', unit: '°C' },
  relative_humidity_pct: { label: 'planning.choice.relative_humidity_pct', unit: '%' },
  wind_speed_m_s: { label: 'planning.choice.wind_speed_m_s', unit: 'm/s' },
}
export const statistics = { min: 'planning.choice.min', max: 'planning.choice.max', mean: 'planning.choice.mean', std: 'planning.choice.std' } as const
export const direction = { minimize: 'planning.choice.minimize', maximize: 'planning.choice.maximize' } as const
export const operator = { at_most: 'planning.choice.at_most', at_least: 'planning.choice.at_least' } as const
const initialCriterion: Criterion = { scope: 'zone', metric: 'temperature_c', statistic: 'mean' }

export function criterionLabel({ scope, metric, statistic }: Criterion, t: ReturnType<typeof translator>) {
  return t(scopes[scope]) + ' · ' + t(metrics[metric].label) + ' · ' + t(statistics[statistic]).toLowerCase()
}

function Select<T extends string>({ label, value, choices, update }: {
  label: string; value: T; choices: Record<T, ChoiceLabel>; update: (value: T) => void
}) {
  const { t } = useLocale()
  return <label>{label}<select value={value} onChange={(event) => update(event.target.value as T)}>
    {Object.entries<ChoiceLabel>(choices).map(([key, name]) => <option key={key} value={key}>{t(name)}</option>)}
  </select></label>
}

function Fields({ value, update }: { value: Criterion; update: (value: Partial<Criterion>) => void }) {
  const { t } = useLocale()
  return <>
    <Select label={t('planning.criteria.territorio')} value={value.scope} choices={scopes} update={(scope) => update({ scope })} />
    <Select label={t('planning.criteria.indicador')} value={value.metric} choices={{
      temperature_c: metrics.temperature_c.label, relative_humidity_pct: metrics.relative_humidity_pct.label,
      wind_speed_m_s: metrics.wind_speed_m_s.label,
    }} update={(metric) => update({ metric })} />
    <Select label={t('planning.criteria.resumen')} value={value.statistic} choices={{ min: statistics.min, max: statistics.max, mean: statistics.mean }}
      update={(statistic) => update({ statistic })} />
  </>
}

export function Preferences({ preferences, change }: { preferences: Preference[]; change: (value: Preference[]) => void }) {
  const { t } = useLocale()
  return <details className="plan-disclosure"><summary>{t('planning.criteria.preferenciasOpcionales')}{' '}{preferences.length}{' '}{t('planning.criteria.de6')}</summary>
    <p>{t('planning.criteria.unaPreferenciaIndicaQueValores')}</p>
    {preferences.map((value, index) => {
      const update = (fields: Partial<Preference>) => change(preferences.map((item, i) => i === index ? { ...item, ...fields } : item))
      return <fieldset className="plan-criteria" key={index}><legend>{t('planning.criteria.preferencia')}{' '}{index + 1}</legend>
        <Fields value={value} update={update} />
        <Select label={t('planning.criteria.prioridad')} value={value.direction} choices={direction} update={(direction) => update({ direction })} />
        <button type="button" className="button" onClick={() => change(preferences.filter((_, i) => i !== index))}>{t('planning.criteria.quitarPreferencia')}{' '}{index + 1}</button>
      </fieldset>
    })}
    <button type="button" className="button" disabled={preferences.length === 6}
      onClick={() => change([...preferences, { ...initialCriterion, direction: 'minimize' }])}>{t('planning.criteria.anadirPreferencia')}</button>
  </details>
}

type Limit = Draft['constraints'][number]
export function Constraints({ constraints, change }: { constraints: Limit[]; change: (value: Limit[]) => void }) {
  const { t } = useLocale()
  return <details className="plan-disclosure"><summary>{t('planning.criteria.limitesDeclarados')}{' '}{constraints.length}{' '}{t('planning.criteria.de6')}</summary>
    <p>{t('planning.criteria.indicaLimitesQueTuQuieras')}</p>
    {constraints.map((value, index) => {
      const update = (fields: Partial<Limit>) => change(constraints.map((item, i) => i === index ? { ...item, ...fields } : item))
      return <fieldset className="plan-criteria" key={index}><legend>{t('planning.criteria.limite')}{' '}{index + 1}</legend>
        <Fields value={value} update={update} />
        <Select<Constraint['operator']> label={t('planning.criteria.condicion')} value={value.operator} choices={operator} update={(operator) => update({ operator })} />
        <label>{t('planning.criteria.valorLimite')}{metrics[value.metric].unit})<input type="number" step="any" min={-1e6} max={1e6} required
          value={value.limit} onChange={(event) => update({ limit: event.target.value })} /></label>
        <button type="button" className="button" onClick={() => change(constraints.filter((_, i) => i !== index))}>{t('planning.criteria.quitarLimite')}{' '}{index + 1}</button>
      </fieldset>
    })}
    <button type="button" className="button" disabled={constraints.length === 6}
      onClick={() => change([...constraints, { ...initialCriterion, operator: 'at_most', limit: '' }])}>{t('planning.criteria.anadirLimite')}</button>
  </details>
}
