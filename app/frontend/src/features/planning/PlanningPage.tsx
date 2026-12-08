import { OutboxError, submitOperation } from '../../app/outbox'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, Route, Routes, useLocation, useNavigate, useParams, useSearchParams } from 'react-router'
import { ApiError, mocksEnabled } from '../../api/http'
import { LocalCopy, LocalDraftControls } from '../../app/local-drafts'
import { useHerd, useHerds, uuidV4 } from '../herds/domain'
import { pilotDomain } from '../weather/fixtures-config'
import { limaDate } from '../weather/presentation'
import { weatherQueries } from '../weather/queries'
import { AlternativeForm } from './AlternativeForm'
import { evaluatePlan, planningError, plansKey, savedPlan, savedPlans, savePlan } from './api'
import type { Evaluation, PlanRequest, Preference, SavedPlan } from './contracts'
import { Preferences } from './criteria'
import { buildAlternatives, emptyAlternative, windowTicks } from './draft'
import { Results } from './Results'
import '../herds/herds.css'
import './planning.css'

const demoOptions = {
  complete: 'Evaluación completa', partial: 'Cobertura parcial', no_coverage: 'Sin cobertura',
  insufficient_data: 'Datos insuficientes', constraint_unmet: 'Límite incumplido',
  selected: 'Selección por preferencias', frontier: 'Varias alternativas no superadas', incomparable: 'Alternativas incomparables',
  snapshot_unavailable: 'Bloque no disponible', revision_conflict: 'Conflicto de revisión', interrupted: 'Conexión interrumpida',
  save_interrupted: 'Guardado con respuesta interrumpida', stored_without_snapshot: 'Plan consultable sin bloque cargado',
  evaluation_timeout: 'Tiempo de evaluación agotado', topology_unavailable: 'Perfil geoespacial no disponible',
}
const historicalFixture = mocksEnabled ? 'planning' : undefined

function OpenPlan() {
  const [id, setId] = useState('')
  const navigate = useNavigate()
  return <details className="plan-disclosure"><summary>Consultar un plan guardado</summary>
    <form onSubmit={(event) => { event.preventDefault(); if (uuidV4.test(id.trim())) navigate('/planificador/' + id.trim()) }}>
      <label>Identificador del plan<input required pattern={uuidV4.source} value={id} onChange={(event) => setId(event.target.value)}
        spellCheck={false} autoCapitalize="none" /></label>
      <button className="button">Abrir plan</button>
    </form>
  </details>
}

const planStates = {
  complete: 'Evaluación completa', partial: 'Cobertura parcial', no_coverage: 'Sin cobertura',
  insufficient_data: 'Datos insuficientes', constraint_unmet: 'Límite incumplido',
}

function SavedPlans({ fixture }: { fixture?: string }) {
  const [params, setParams] = useSearchParams()
  const herd = params.get('rebano') ?? ''
  const after = params.get('desde')
  const heading = useRef<HTMLHeadingElement>(null)
  const [herdCursor, setHerdCursor] = useState<string | null>(null)
  const herds = useHerds(herdCursor, '')
  const selected = useHerd(herd, '')
  const page = useQuery(savedPlans(herd, after, fixture))
  const items = herds.data?.herds ?? []
  function browse(id: string, cursor?: string) {
    setParams((current) => {
      const next = new URLSearchParams(current)
      if (id) next.set('rebano', id)
      else next.delete('rebano')
      if (cursor) next.set('desde', cursor)
      else next.delete('desde')
      return next
    })
  }
  const date = (stamp: string) => limaDate(stamp, true)
  return <section className="plan-disclosure" aria-labelledby="saved-plans">
    <h2 id="saved-plans" ref={heading} tabIndex={-1}>Planes guardados</h2>
    <label>Rebaño de los planes guardados
      <select value={herd} onChange={(event) => browse(event.target.value)}>
        <option value="">Elige un rebaño</option>
        {herd && !items.some((item) => item.id === herd) && <option value={herd}>{selected.data?.name ?? herd}
          {selected.data?.archived_at ? ' (archivado)' : ''}</option>}
        {items.map((item) => <option key={item.id} value={item.id}>{item.name}{item.archived_at ? ' (archivado)' : ''}</option>)}
      </select>
    </label>
    {herds.isPending && <p role="status">Cargando rebaños…</p>}
    {herds.isError && <><p role="alert">{planningError(herds.error)}</p>
      <button className="button" onClick={() => void herds.refetch()}>Reintentar rebaños</button></>}
    {herds.isSuccess && !items.length && <p>No hay rebaños registrados.</p>}
    <div className="plan-actions">
      {herdCursor && <button className="button" onClick={() => setHerdCursor(null)}>Primeros rebaños</button>}
      {herds.data?.next_cursor && <button className="button" onClick={() => setHerdCursor(herds.data.next_cursor)}>Más rebaños</button>}
    </div>
    <details>
      <summary>Buscar un rebaño por identificador</summary>
      <form onSubmit={(event) => {
        event.preventDefault()
        const id = String(new FormData(event.currentTarget).get('herd') ?? '')
        if (uuidV4.test(id)) browse(id)
      }}>
        <label>Identificador del rebaño activo o archivado
          <input name="herd" required pattern={uuidV4.source} spellCheck={false} autoCapitalize="none" />
        </label>
        <button className="button">Consultar sus planes</button>
      </form>
    </details>
    {herd && !uuidV4.test(herd) && <p role="alert">Elige un identificador de rebaño válido.</p>}
    {page.isLoading && <p role="status">Consultando planes…</p>}
    {page.isError && <><p role="alert">{planningError(page.error)}</p>
      <button className="button" onClick={() => void page.refetch()}>Reintentar planes</button></>}
    {page.data && <div aria-live="polite">
      {!page.data.plans.length && <p>No hay planes guardados en esta página.</p>}
      <ul>{page.data.plans.map((plan) => <li className="plan-result" key={plan.id}>
        <p><Link className="button" to={{ pathname: '/planificador/' + plan.id, search: params.toString() }}>
          Abrir plan {date(plan.evaluated_at)}
        </Link></p>
        <p>Ventana histórica · {date(plan.from)} a {date(plan.to)}</p>
        <p>{planStates[plan.status]} · {plan.snapshot_available ? 'Bloque histórico cargado' : 'Bloque histórico no cargado'}</p>
        <p>Identificador · {plan.id}</p>
      </li>)}</ul>
    </div>}
    <div className="plan-actions">
      {after && <button className="button" onClick={() => { heading.current?.focus(); browse(herd) }}>Planes más recientes</button>}
      {page.data?.next_cursor && <button className="button" onClick={() => { heading.current?.focus(); browse(herd, page.data.next_cursor ?? undefined) }}>Planes anteriores</button>}
    </div>
  </section>
}

function Planner() {
  const client = useQueryClient()
  const location = useLocation()
  const reviewPlan = (mocksEnabled ? undefined : location.state?.reviewPlan) as PlanRequest | undefined
  const [params, setParams] = useSearchParams()
  const fixture = mocksEnabled ? params.get('prueba') ?? 'complete' : undefined
  const catalog = useQuery(weatherQueries.catalog({ mode: 'historical', domain: pilotDomain }, historicalFixture))
  const blocks = catalog.data?.forecasts.filter((forecast) => forecast.model === 'M03@1'
    && /^[a-f0-9]{64}$/.test(forecast.forecast_id) && forecast.hours?.length) ?? []
  const [block, setBlock] = useState(reviewPlan?.snapshot_id ?? '')
  const snapshot = blocks.find((forecast) => forecast.forecast_id === (block || blocks[0]?.forecast_id))
  const hours = snapshot?.hours?.filter((hour) => windowTicks(hour, hour).length > 0) ?? []
  const [drafts, setDrafts] = useState(() => reviewPlan?.alternatives.map(({ constraints, ...option }) => ({
    ...option, constraints: (constraints ?? []).map((constraint) => ({ ...constraint, limit: String(constraint.limit) })),
  })) ?? [emptyAlternative()])
  const [preferences, setPreferences] = useState<Preference[]>(reviewPlan?.preferences ?? [])
  const [evaluation, setEvaluation] = useState<Evaluation>()
  const [selected, setSelected] = useState('')
  const [active, setActive] = useState(false)
  const [cancelled, setCancelled] = useState(false)
  const [error, setError] = useState('')
  const [receipt, setReceipt] = useState<SavedPlan>()
  const [changedAtSave, setChangedAtSave] = useState(false)
  const [saving, setSaving] = useState(false)
  const evaluationOperation = useRef<{ key: string; body: PlanRequest } | undefined>(undefined)
  const saveOperation = useRef<PlanRequest | undefined>(undefined)
  const running = useRef<AbortController | undefined>(undefined)
  const saveRunning = useRef(false)
  const resultHeading = useRef<HTMLHeadingElement>(null)
  const issue = useRef<HTMLParagraphElement>(null)
  const key = JSON.stringify([snapshot?.forecast_id, drafts, preferences, fixture])
  const stale = evaluation && key !== evaluationOperation.current?.key

  useEffect(() => () => running.current?.abort(), [])
  useEffect(() => { if (error) issue.current?.focus() }, [error])
  useEffect(() => { if (evaluation) resultHeading.current?.focus() }, [evaluation])

  const write = useMutation({ mutationFn: async (body: PlanRequest) => {
    if (mocksEnabled) return savePlan(body, fixture)
    const plan = await submitOperation<SavedPlan>({ kind: 'plan', body })
    if (!plan) throw new OutboxError('Consulta el plan en Trabajo pendiente.')
    return plan
  }, retry: false, networkMode: 'always' })

  async function compare(event: FormEvent) {
    event.preventDefault()
    if (!snapshot || running.current || saveOperation.current) return
    setError('')
    setCancelled(false)
    try {
      const alternatives = buildAlternatives(drafts, preferences)
      if (alternatives.some((option) => !hours.includes(option.from) || !hours.includes(option.to))) {
        throw new Error('Elige los extremos de cada ventana en el catálogo vigente.')
      }
      if (evaluationOperation.current?.key !== key) {
        evaluationOperation.current = { key, body: {
          id: crypto.randomUUID(), snapshot_id: snapshot.forecast_id, alternatives, ...(preferences.length ? { preferences } : {}),
        } }
      }
    } catch (failure) {
      setError((failure as Error).message)
      return
    }
    const operation = new AbortController()
    running.current = operation
    setActive(true)
    setEvaluation(undefined)
    setReceipt(undefined)
    setSelected('')
    try { setEvaluation(await evaluatePlan(evaluationOperation.current.body, operation.signal, fixture)) }
    catch (failure) {
      if (operation.signal.aborted) setCancelled(true)
      else setError(planningError(failure))
    } finally {
      running.current = undefined
      setActive(false)
    }
  }

  async function persist() {
    if (saveRunning.current || !evaluation || stale) return
    const alternative = evaluation.request.alternatives.find((item) => item.id === selected)
    if (!alternative) return
    const body = saveOperation.current ?? { ...evaluation.request, id: crypto.randomUUID(), alternatives: [alternative] }
    saveOperation.current = body
    saveRunning.current = true
    setSaving(true)
    setError('')
    try {
      const plan = await write.mutateAsync(body)
      // P03 preserves the result for the same receipt; compare the selected observation independently of Pareto.
      const original = evaluation.results.find((item) => item.id === selected)
      const canonical = (value: unknown) => JSON.stringify(value, (_, item: unknown) =>
        item && typeof item === 'object' && !Array.isArray(item) ? Object.fromEntries(Object.entries(item).sort(([a], [b]) => a.localeCompare(b))) : item)
      setChangedAtSave(canonical(original) !== canonical(plan.evaluation.results[0]))
      setReceipt(plan)
      const herdId = body.alternatives[0].herd.id
      void client.invalidateQueries({ queryKey: plansKey(herdId) })
      setParams((current) => {
        const next = new URLSearchParams(current)
        next.set('rebano', herdId)
        next.delete('desde')
        return next
      }, { replace: true })
      saveOperation.current = undefined
    } catch (failure) {
      setError(failure instanceof OutboxError ? failure.message : planningError(failure))
      if (failure instanceof ApiError && failure.status && [404, 409, 422].includes(failure.status)) {
        saveOperation.current = undefined
        setEvaluation(undefined)
        setSelected('')
      }
    } finally {
      saveRunning.current = false
      setSaving(false)
    }
  }

  const frozen = active || saving || Boolean(saveOperation.current)
  return <div className="planner">
    <header className="plan-header"><h1>Planificador</h1>
      <p>Compara horarios y territorios con datos meteorológicos históricos. Elige qué alternativa quieres guardar.</p></header>
    <SavedPlans fixture={fixture} />
    <OpenPlan />
    {mocksEnabled && <details className="plan-disclosure"><summary>Demostración con datos sintéticos</summary>
      <label>Escenario de prueba<select disabled={frozen} value={fixture} onChange={(event) => setParams((current) => { const next = new URLSearchParams(current); next.set('prueba', event.target.value); return next }, { replace: true })}>
        {Object.entries(demoOptions).map(([id, name]) => <option key={id} value={id}>{name}</option>)}
      </select></label>
    </details>}
    <form className="surface plan-editor" noValidate aria-describedby={error ? 'plan-error' : undefined} onSubmit={compare}>
      <fieldset disabled={frozen}>
        <legend><h2>Preparar alternativas</h2></legend>
        <LocalDraftControls key={fixture ?? 'real'} slot={`planner:${fixture ?? 'real'}`}
          value={{ block: snapshot?.forecast_id ?? block, drafts, preferences }}
          restore={(saved) => {
            setBlock(saved.block)
            setDrafts(saved.drafts)
            setPreferences(saved.preferences)
          }} />
        {catalog.isPending && <p role="status">Cargando horarios históricos…</p>}
        {catalog.isError && <><p role="alert">{planningError(catalog.error)}</p>
          <button type="button" className="button" onClick={() => void catalog.refetch()}>Volver a consultar horarios</button></>}
        {catalog.isSuccess && !blocks.length && <p>No hay bloques históricos M03@1 con horas disponibles.</p>}
        {snapshot && <label>Bloque histórico<select value={snapshot.forecast_id} onChange={(event) => {
          setBlock(event.target.value)
          setDrafts(drafts.map((draft) => ({ ...draft, from: '', to: '' })))
        }}>
          {blocks.map((item) => <option key={item.forecast_id} value={item.forecast_id}>
            {limaDate(item.valid_from, true)} a {limaDate(item.valid_to, true)} · {item.model}</option>)}
        </select></label>}
        {drafts.map((draft, index) => <fieldset className="plan-alternative" key={draft.id}>
          <legend>Alternativa {index + 1}</legend>
          <AlternativeForm value={draft} change={(value) => setDrafts(drafts.map((item) => item.id === draft.id ? value : item))} hours={hours} />
          <div className="plan-actions">
            <button type="button" className="button" disabled={drafts.length === 8}
              onClick={() => setDrafts([...drafts, { ...draft, id: crypto.randomUUID() }])}>Duplicar alternativa {index + 1}</button>
            {drafts.length > 1 && <button type="button" className="button"
              onClick={() => setDrafts(drafts.filter((item) => item.id !== draft.id))}>Quitar alternativa {index + 1}</button>}
          </div>
        </fieldset>)}
        <Preferences preferences={preferences} change={setPreferences} />
        <div className="plan-actions">
          <button type="button" className="button" disabled={drafts.length === 8}
            onClick={() => setDrafts([...drafts, emptyAlternative()])}>Añadir alternativa</button>
          <button className="button herd-primary" disabled={!hours.length}>Evaluar {drafts.length === 1 ? 'alternativa' : 'alternativas'}</button>
        </div>
      </fieldset>
      {active && <div className="plan-actions"><p role="status">Evaluando alternativas…</p>
        <button type="button" className="button" onClick={() => running.current?.abort()}>Cancelar evaluación</button></div>}
      {cancelled && <p role="status">Evaluación cancelada. Puedes repetir la consulta.</p>}
      {error && <p id="plan-error" tabIndex={-1} ref={issue} role="alert">{error}</p>}
    </form>
    {stale && <p role="status">El borrador cambió. Evalúa de nuevo para consultar resultados de las entradas actuales.</p>}
    {evaluation && !stale && !receipt && <section className="surface plan-editor" aria-labelledby="plan-results">
      <h2 ref={resultHeading} tabIndex={-1} id="plan-results">Resultados de la evaluación</h2>
      <Results evaluation={evaluation} selected={selected} choose={frozen ? undefined : setSelected} />
      <button className="button herd-primary" disabled={!selected || saving} onClick={() => void persist()}>
        {saving ? 'Guardando…' : saveOperation.current ? 'Repetir el mismo guardado' : 'Guardar alternativa elegida'}</button>
      {saveOperation.current && !saving && <p role="status">Guardado sin confirmar. El reintento conserva el identificador y todas las entradas.
        {!mocksEnabled && <> <Link to="/ajustes#trabajo-pendiente">Trabajo pendiente</Link></>}
      </p>}
    </section>}
    {receipt && <section className="surface plan-editor">
      <h2>Plan guardado</h2>
      {changedAtSave && <p>La evaluación guardada difiere de la temporal. A continuación se muestran los datos persistidos.</p>}
      <p role="status">Identificador · {receipt.id}</p>
      <Link className="button" to={{ pathname: '/planificador/' + receipt.id, search: params.toString() }}>Consultar plan guardado</Link>
      {changedAtSave && <Results evaluation={receipt.evaluation} />}
    </section>}
  </div>
}

function Saved() {
  const { id = '' } = useParams()
  const [params] = useSearchParams()
  const query = useQuery({ ...savedPlan(id), enabled: uuidV4.test(id) })
  return <div className="planner"><h1>Plan guardado</h1><Link className="button" to={{ pathname: "/planificador", search: params.toString(), hash: "#saved-plans" }}>Volver a planes guardados</Link>
    {!uuidV4.test(id) ? <p role="alert">Revisa el identificador del plan. Debe ser un UUID válido.</p> : <>
      {query.isPending && <p role="status">Consultando plan…</p>}
      {query.isError && <><p role="alert">{planningError(query.error)}</p><button className="button" onClick={() => void query.refetch()}>Volver a intentar</button></>}
      {!mocksEnabled && <LocalCopy key={id} slot={`plan:${id}`} value={query.data}>
        {(plan) => <>
          <p>Plan histórico {plan.id} · Evaluado el {limaDate(plan.evaluated_at)}</p>
          <p>La disponibilidad del bloque en el servicio requiere una consulta.</p>
          <Results evaluation={plan.evaluation} />
        </>}
      </LocalCopy>}
      {query.data && <section className="surface plan-editor"><h2>Evaluación guardada</h2>
        <p>Identificador · {query.data.id}</p><p>Evaluado el {limaDate(query.data.evaluated_at)}</p>
        <p>{query.data.snapshot_available ? 'El bloque histórico está cargado en el servicio de planificación.' : 'El bloque histórico no está cargado. Puedes consultar el resultado guardado.'}
          {' '}Reproducir el cálculo requiere las entradas originales y la versión compatible del motor.</p>
        <Results evaluation={query.data.evaluation} />
      </section>}
    </>}
  </div>
}

export default function PlanningPage() {
  return <Routes><Route index element={<Planner />} /><Route path=":id" element={<Saved />} /></Routes>
}
