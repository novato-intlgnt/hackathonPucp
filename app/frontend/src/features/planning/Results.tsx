import { useLocale } from '../../i18n/LocaleProvider'
import { peruvianNumber } from '../../i18n/runtime'
import { useState } from 'react'
import { limaDate } from '../weather/presentation'
import type { Evaluation, Metrics, Metric, TerritoryResult } from './contracts'
import { criterionLabel, direction, metrics, operator, scopes, statistics } from './criteria'
import { Coverage } from './coverage'

const states = {
  complete: 'Cobertura y datos completos',
  partial: 'Cobertura o datos parciales',
  no_coverage: 'Sin cobertura',
  insufficient_data: 'Datos insuficientes',
  constraint_unmet: 'Límite declarado incumplido',
}
const outcomes = { met: 'Cumplida', violated: 'Incumplida', not_evaluable: 'Sin datos suficientes para verificar' }
const format = peruvianNumber({ maximumFractionDigits: 2 })
const number = (value: number | null | undefined) => value == null ? 'Sin datos' : format.format(value)
const indicators = Object.keys(metrics) as Metric[]

function Indicators({ values }: { values: Metrics }) {
  return <dl className="plan-metrics">{indicators.map((metric) => <div key={metric}>
    <dt>{metrics[metric].label} ({metrics[metric].unit})</dt>
    <dd>{Object.entries(statistics).map(([key, label]) =>
      label + ' ' + number(values[metric][key as keyof Metrics[Metric]])).join(' · ')}</dd>
  </div>)}</dl>
}

function Territory({ title, result, snapshot }: { title: string; result: TerritoryResult; snapshot: Evaluation['snapshot'] }) {
  const { t } = useLocale()
  const [details, setDetails] = useState(false)
  return <section className="plan-territory">
    <h4>{title} · {states[result.status]}</h4>
    <p>{result.footprint_covers_geometry ? t('planning.results.laHuellaCubreTodaLa') : t('planning.results.laGeometriaNoEstaTotalmente')}
      {' '}{result.cell_count}{' '}{t('planning.results.celdasIntersectadas')}{' '}{result.valid_pairs}{' '}{t('planning.results.de')}{' '}{result.expected_pairs}{' '}{t('planning.results.paresCeldaInstanteValidos')}{' '}{' '}{result.valid_hours}{' '}{t('planning.results.instantesConMuestras')}</p>
    {result.missing_hours.length > 0 && <p>{t('planning.results.instantesAusentes')}{' '}{result.missing_hours.map((hour) => limaDate(hour, true)).join(' · ')}</p>}
    {result.metrics ? <Indicators values={result.metrics} /> : <p>{t('planning.results.sinMuestrasParaLosIndicadores')}</p>}
    {result.mean_wind_vector && <p>{t('planning.results.vectorMedioDelViento')}{' '}{number(result.mean_wind_vector.speed_m_s)}{' '}{t('planning.results.mSDireccionDeOrigen')}{' '}{result.mean_wind_vector.direction_from_deg === null
      ? t('planning.results.indefinida') : number(result.mean_wind_vector.direction_from_deg) + '°'}.</p>}
    <details onToggle={(event) => setDetails(event.currentTarget.open)}>
      <summary>{t('planning.results.resultadosPorInstante')}</summary>
      {details && <ol className="plan-hours">{result.by_hour.map((hour) => <li key={hour.valid_at}>
        <strong>{limaDate(hour.valid_at, true)} · {hour.valid_cells}{' '}{t('planning.results.celdasValidas')}</strong>
        {hour.metrics ? <Indicators values={hour.metrics} /> : <p>{t('planning.results.sinMuestrasValidas')}</p>}
      </li>)}</ol>}
    </details>
    {result.cell_count > 0 && <Coverage snapshot={snapshot} cells={result.cells} hour={result.materialized_hours[0]} />}
  </section>
}

export function Results({ evaluation, selected, choose }: {
  evaluation: Evaluation; selected?: string; choose?: (id: string) => void
}) {
  const { t } = useLocale()
  const { results, comparison, snapshot, request } = evaluation
  const label = (id: string) => 'Alternativa ' + (results.findIndex((result) => result.id === id) + 1)
  return <>
    <p>{t('planning.results.datosHistoricos')}{' '}{snapshot.model} · {snapshot.source}</p>
    <p>{t('planning.results.mediasAritmeticasDeLasMuestras')}{' '}{snapshot.grid.resolution_km}{' '}{t('planning.results.km')}</p>
    {results.map((result, index) => {
      const option = request.alternatives[index]
      return <article className="plan-result" key={result.id}>
        <h3>{label(result.id)} · {states[result.status]}</h3>
        <p>{limaDate(option.from, true)}{' '}{t('planning.results.a')}{' '}{limaDate(option.to, true)} · {result.ticks.length}{' '}{t('planning.results.instantes')}</p>
        <Territory title={t('planning.results.pastura')} result={result.territories.zone} snapshot={snapshot} />
        {result.territories.route && <Territory title={t('planning.results.recorridoDeclarado')} result={result.territories.route} snapshot={snapshot} />}
        <details><summary>{t('planning.results.reglasYLimitesDeclarados')}</summary><ul>{result.rules.map((rule, i) => <li key={i}>
          {rule.id === 'declared_limit'
            ? criterionLabel(rule.input) + ' · ' + operator[rule.input.operator] + ' ' + number(rule.input.limit) + ' ' + metrics[rule.input.metric].unit
              + ' ? valor observado ' + number(rule.value)
            : rule.id === 'references_current' ? t('planning.results.referenciasActivasYVigentes') : t('planning.results.soporteMeteorologicoCompleto')}
          {' · '}{outcomes[rule.outcome]}
        </li>)}</ul></details>
        {choose && <label className="plan-radio"><input type="radio" name="plan-choice" checked={selected === result.id}
          onChange={() => choose(result.id)} />{' '}{t('planning.results.elegir')}{' '}{label(result.id).toLowerCase()}{' '}{t('planning.results.paraGuardar')}</label>}
      </article>
    })}
    <section className="plan-result" aria-label={t('planning.results.comparacion')}>
      <h3>{t('planning.results.comparacion')}</h3>
      <p>{comparison.status === 'incomparable' ? t('planning.results.lasAlternativasElegiblesDifierenEn')
        : comparison.status === 'pareto' ? t('planning.results.elResultadoComparaLosValores')
          : t('planning.results.comparacionDescriptivaDeLasCondiciones')}</p>
      {comparison.selected && <p>{t('planning.results.segunTusPreferenciasElCalculo')}{' '}{label(comparison.selected).toLowerCase()}{t('planning.results.tuEligesQueGuardar')}</p>}
      {comparison.frontier.length > 0 && <p>{t('planning.results.alternativasNoSuperadasEnConjunto')}{' '}{comparison.frontier.map(label).join(', ')}</p>}
      {comparison.frontier.length > 1 && <p>{t('planning.results.lasPreferenciasDejanVariasOpciones')}</p>}
      {comparison.dominates.length > 0 && <details><summary>{t('planning.results.relacionesEntreAlternativas')}</summary><ul>
        {comparison.dominates.map(([a, b]) => <li key={a + b}>{label(a)}{' '}{t('planning.results.superaA')}{' '}{label(b).toLowerCase()}{' '}{t('planning.results.segunLosCriteriosDeclarados')}</li>)}
      </ul></details>}
      {Object.keys(comparison.excluded).length > 0 && <p>{t('planning.results.fueraDeLaSeleccionMatematica')}{' '}{Object.keys(comparison.excluded).map(label).join(', ')}</p>}
      {comparison.criteria.map((item, index) => <section key={index}>
        <h4>{criterionLabel(item)} ({metrics[item.metric].unit})</h4>
        <p>{direction[item.direction]}</p>
        <dl>{results.map(({ id }) => <div key={id}><dt>{label(id)}</dt><dd>{number(comparison.values[id]?.[index])}</dd></div>)}</dl>
      </section>)}
    </section>
    <details className="plan-disclosure"><summary>{t('planning.results.procedenciaYReferenciasDeEsta')}</summary>
      <dl><dt>{t('planning.results.huellaDelArtefacto')}</dt><dd>{snapshot.forecast_id}</dd><dt>{t('planning.results.procedenciaGfs')}</dt><dd>{snapshot.snapshot_id}</dd>
        <dt>{t('planning.results.motorYReglas')}</dt><dd>{evaluation.algorithm} · {evaluation.rules_version}</dd></dl>
      {request.alternatives.map((item) => <div key={item.id}><h4>{label(item.id)}</h4>
        <ul><li>{t('planning.results.rebano')}{' '}{item.herd.id}{' '}{t('planning.results.revision')}{' '}{item.herd.version}</li><li>{t('planning.results.pastura')}{' '}{item.zone.id}{' '}{t('planning.results.revision')}{' '}{item.zone.version}</li>
          {item.route && <li>{t('planning.results.recorrido')}{' '}{item.route.id}{' '}{t('planning.results.revision')}{' '}{item.route.version}</li>}</ul></div>)}
    </details>
  </>
}
