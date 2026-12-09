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
  const [details, setDetails] = useState(false)
  return <section className="plan-territory">
    <h4>{title} · {states[result.status]}</h4>
    <p>{result.footprint_covers_geometry ? 'La huella cubre toda la geometría.' : 'La geometría no está totalmente cubierta por la huella.'}
      {' '}{result.cell_count} celdas intersectadas. {result.valid_pairs} de {result.expected_pairs} pares celda–instante válidos.
      {' '}{result.valid_hours} instantes con muestras.</p>
    {result.missing_hours.length > 0 && <p>Instantes ausentes · {result.missing_hours.map((hour) => limaDate(hour, true)).join(' · ')}</p>}
    {result.metrics ? <Indicators values={result.metrics} /> : <p>Sin muestras para los indicadores.</p>}
    {result.mean_wind_vector && <p>Vector medio del viento · {number(result.mean_wind_vector.speed_m_s)} m/s, dirección de origen {result.mean_wind_vector.direction_from_deg === null
      ? 'indefinida' : number(result.mean_wind_vector.direction_from_deg) + '°'}.</p>}
    <details onToggle={(event) => setDetails(event.currentTarget.open)}>
      <summary>Resultados por instante</summary>
      {details && <ol className="plan-hours">{result.by_hour.map((hour) => <li key={hour.valid_at}>
        <strong>{limaDate(hour.valid_at, true)} · {hour.valid_cells} celdas válidas</strong>
        {hour.metrics ? <Indicators values={hour.metrics} /> : <p>Sin muestras válidas</p>}
      </li>)}</ol>}
    </details>
    {result.cell_count > 0 && <Coverage snapshot={snapshot} cells={result.cells} hour={result.materialized_hours[0]} />}
  </section>
}

export function Results({ evaluation, selected, choose }: {
  evaluation: Evaluation; selected?: string; choose?: (id: string) => void
}) {
  const { results, comparison, snapshot, request } = evaluation
  const label = (id: string) => 'Alternativa ' + (results.findIndex((result) => result.id === id) + 1)
  return <>
    <p>Datos históricos · {snapshot.model} · {snapshot.source}</p>
    <p>Medias aritméticas de las muestras consideradas, sin ponderación por área o longitud. Resolución nominal de {snapshot.grid.resolution_km} km.</p>
    {results.map((result, index) => {
      const option = request.alternatives[index]
      return <article className="plan-result" key={result.id}>
        <h3>{label(result.id)} · {states[result.status]}</h3>
        <p>{limaDate(option.from, true)} a {limaDate(option.to, true)} · {result.ticks.length} instantes</p>
        <Territory title="Pastura" result={result.territories.zone} snapshot={snapshot} />
        {result.territories.route && <Territory title="Recorrido declarado" result={result.territories.route} snapshot={snapshot} />}
        <details><summary>Reglas y límites declarados</summary><ul>{result.rules.map((rule, i) => <li key={i}>
          {rule.id === 'declared_limit'
            ? criterionLabel(rule.input) + ' · ' + operator[rule.input.operator] + ' ' + number(rule.input.limit) + ' ' + metrics[rule.input.metric].unit
              + ' ? valor observado ' + number(rule.value)
            : rule.id === 'references_current' ? 'Referencias activas y vigentes' : 'Soporte meteorológico completo'}
          {' · '}{outcomes[rule.outcome]}
        </li>)}</ul></details>
        {choose && <label className="plan-radio"><input type="radio" name="plan-choice" checked={selected === result.id}
          onChange={() => choose(result.id)} /> Elegir {label(result.id).toLowerCase()} para guardar</label>}
      </article>
    })}
    <section className="plan-result" aria-label="Comparación">
      <h3>Comparación</h3>
      <p>{comparison.status === 'incomparable' ? 'Las alternativas elegibles difieren en rebaño, duración o tipos de territorio. Compara los indicadores por separado.'
        : comparison.status === 'pareto' ? 'El resultado compara los valores según tus preferencias declaradas.'
          : 'Comparación descriptiva de las condiciones observadas.'}</p>
      {comparison.selected && <p>Según tus preferencias, el cálculo identifica {label(comparison.selected).toLowerCase()}. Tú eliges qué guardar.</p>}
      {comparison.frontier.length > 0 && <p>Alternativas no superadas en conjunto · {comparison.frontier.map(label).join(', ')}</p>}
      {comparison.frontier.length > 1 && <p>Las preferencias dejan varias opciones por empate o compensaciones entre indicadores.</p>}
      {comparison.dominates.length > 0 && <details><summary>Relaciones entre alternativas</summary><ul>
        {comparison.dominates.map(([a, b]) => <li key={a + b}>{label(a)} supera a {label(b).toLowerCase()} según los criterios declarados.</li>)}
      </ul></details>}
      {Object.keys(comparison.excluded).length > 0 && <p>Fuera de la selección matemática por cobertura, datos o límites · {Object.keys(comparison.excluded).map(label).join(', ')}</p>}
      {comparison.criteria.map((item, index) => <section key={index}>
        <h4>{criterionLabel(item)} ({metrics[item.metric].unit})</h4>
        <p>{direction[item.direction]}</p>
        <dl>{results.map(({ id }) => <div key={id}><dt>{label(id)}</dt><dd>{number(comparison.values[id]?.[index])}</dd></div>)}</dl>
      </section>)}
    </section>
    <details className="plan-disclosure"><summary>Procedencia y referencias de esta evaluación</summary>
      <dl><dt>Huella del artefacto</dt><dd>{snapshot.forecast_id}</dd><dt>Procedencia GFS</dt><dd>{snapshot.snapshot_id}</dd>
        <dt>Motor y reglas</dt><dd>{evaluation.algorithm} · {evaluation.rules_version}</dd></dl>
      {request.alternatives.map((item) => <div key={item.id}><h4>{label(item.id)}</h4>
        <ul><li>Rebaño {item.herd.id} · revisión {item.herd.version}</li><li>Pastura {item.zone.id} · revisión {item.zone.version}</li>
          {item.route && <li>Recorrido {item.route.id} · revisión {item.route.version}</li>}</ul></div>)}
    </details>
  </>
}
