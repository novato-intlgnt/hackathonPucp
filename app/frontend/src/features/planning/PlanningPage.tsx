import { errorText, message } from '../../i18n/runtime'
import { useLocale } from '../../i18n/LocaleProvider'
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
  complete: 'planning.status.complete', partial: 'planning.status.partial', no_coverage: 'planning.status.noCoverage',
  insufficient_data: 'planning.status.insufficientData', constraint_unmet: 'planning.status.constraintUnmet',
  selected: 'planning.status.selected', frontier: 'planning.status.frontier', incomparable: 'planning.status.incomparable',
  snapshot_unavailable: 'planning.status.snapshotUnavailable', revision_conflict: 'planning.status.revisionConflict', interrupted: 'planning.status.interrupted',
  save_interrupted: 'planning.status.saveInterrupted', stored_without_snapshot: 'planning.status.storedWithoutSnapshot',
  evaluation_timeout: 'planning.status.evaluationTimeout', topology_unavailable: 'planning.status.topologyUnavailable',
} as const
const historicalFixture = mocksEnabled ? 'planning' : undefined

function OpenPlan() {
  const { t } = useLocale()
  const [id, setId] = useState('')
  const navigate = useNavigate()
  return <details className="plan-disclosure"><summary>{t('planning.planningPage.consultarUnPlanGuardado')}</summary>
    <form onSubmit={(event) => { event.preventDefault(); if (uuidV4.test(id.trim())) navigate('/planificador/' + id.trim()) }}>
      <label>{t('planning.planningPage.identificadorDelPlan')}<input required pattern={uuidV4.source} value={id} onChange={(event) => setId(event.target.value)}
        spellCheck={false} autoCapitalize="none" /></label>
      <button className="button">{t('planning.planningPage.abrirPlan')}</button>
    </form>
  </details>
}

const planStates = {
  complete: 'planning.status.complete', partial: 'planning.status.partial', no_coverage: 'planning.status.noCoverage',
  insufficient_data: 'planning.status.insufficientData', constraint_unmet: 'planning.status.constraintUnmet',
} as const

function SavedPlans({ fixture }: { fixture?: string }) {
  const { t } = useLocale()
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
    <h2 id="saved-plans" ref={heading} tabIndex={-1}>{t('planning.planningPage.planesGuardados')}</h2>
    <label>{t('planning.planningPage.rebanoDeLosPlanesGuardados')}{' '}<select value={herd} onChange={(event) => browse(event.target.value)}>
        <option value="">{t('planning.planningPage.eligeUnRebano')}</option>
        {herd && !items.some((item) => item.id === herd) && <option value={herd}>{selected.data?.name ?? herd}
          {selected.data?.archived_at ? t('planning.planningPage.archivado') : ''}</option>}
        {items.map((item) => <option key={item.id} value={item.id}>{item.name}{item.archived_at ? t('planning.planningPage.archivado') : ''}</option>)}
      </select>
    </label>
    {herds.isPending && <p role="status">{t('planning.planningPage.cargandoRebanos')}</p>}
    {herds.isError && <><p role="alert">{planningError(herds.error, t)}</p>
      <button className="button" onClick={() => void herds.refetch()}>{t('planning.planningPage.reintentarRebanos')}</button></>}
    {herds.isSuccess && !items.length && <p>{t('planning.planningPage.noHayRebanosRegistrados')}</p>}
    <div className="plan-actions">
      {herdCursor && <button className="button" onClick={() => setHerdCursor(null)}>{t('planning.planningPage.primerosRebanos')}</button>}
      {herds.data?.next_cursor && <button className="button" onClick={() => setHerdCursor(herds.data.next_cursor)}>{t('planning.planningPage.masRebanos')}</button>}
    </div>
    <details>
      <summary>{t('planning.planningPage.buscarUnRebanoPorIdentificador')}</summary>
      <form onSubmit={(event) => {
        event.preventDefault()
        const id = String(new FormData(event.currentTarget).get('herd') ?? '')
        if (uuidV4.test(id)) browse(id)
      }}>
        <label>{t('planning.planningPage.identificadorDelRebanoActivoO')}{' '}<input name="herd" required pattern={uuidV4.source} spellCheck={false} autoCapitalize="none" />
        </label>
        <button className="button">{t('planning.planningPage.consultarSusPlanes')}</button>
      </form>
    </details>
    {herd && !uuidV4.test(herd) && <p role="alert">{t('planning.planningPage.eligeUnIdentificadorDeRebano')}</p>}
    {page.isLoading && <p role="status">{t('planning.planningPage.consultandoPlanes')}</p>}
    {page.isError && <><p role="alert">{planningError(page.error, t)}</p>
      <button className="button" onClick={() => void page.refetch()}>{t('planning.planningPage.reintentarPlanes')}</button></>}
    {page.data && <div aria-live="polite">
      {!page.data.plans.length && <p>{t('planning.planningPage.noHayPlanesGuardadosEn')}</p>}
      <ul>{page.data.plans.map((plan) => <li className="plan-result" key={plan.id}>
        <p><Link className="button" to={{ pathname: '/planificador/' + plan.id, search: params.toString() }}>{t('planning.planningPage.abrirPlan')}{' '}{date(plan.evaluated_at)}
        </Link></p>
        <p>{t('planning.planningPage.ventanaHistorica')}{' '}{date(plan.from)}{' '}{t('planning.planningPage.a')}{' '}{date(plan.to)}</p>
        <p>{t(planStates[plan.status])} · {plan.snapshot_available ? t('planning.planningPage.bloqueHistoricoCargado') : t('planning.planningPage.bloqueHistoricoNoCargado')}</p>
        <p>{t('planning.planningPage.identificador')}{' '}{plan.id}</p>
      </li>)}</ul>
    </div>}
    <div className="plan-actions">
      {after && <button className="button" onClick={() => { heading.current?.focus(); browse(herd) }}>{t('planning.planningPage.planesMasRecientes')}</button>}
      {page.data?.next_cursor && <button className="button" onClick={() => { heading.current?.focus(); browse(herd, page.data.next_cursor ?? undefined) }}>{t('planning.planningPage.planesAnteriores')}</button>}
    </div>
  </section>
}

function Planner() {
  const { t } = useLocale()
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
  const [error, setError] = useState<{ detail: Error } | { failure: unknown }>()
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
    if (!plan) throw new OutboxError(message('planning.validation.missingPlan'))
    return plan
  }, retry: false, networkMode: 'always' })

  async function compare(event: FormEvent) {
    event.preventDefault()
    if (!snapshot || running.current || saveOperation.current) return
    setError(undefined)
    setCancelled(false)
    try {
      const alternatives = buildAlternatives(drafts, preferences)
      if (alternatives.some((option) => !hours.includes(option.from) || !hours.includes(option.to))) {
        throw message('planning.validation.currentWindow')
      }
      if (evaluationOperation.current?.key !== key) {
        evaluationOperation.current = { key, body: {
          id: crypto.randomUUID(), snapshot_id: snapshot.forecast_id, alternatives, ...(preferences.length ? { preferences } : {}),
        } }
      }
    } catch (failure) {
      setError({ detail: failure as Error })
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
      else setError({ failure })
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
    setError(undefined)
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
      setError(failure instanceof OutboxError ? { detail: failure } : { failure })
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
    <header className="plan-header"><h1>{t('planning.planningPage.planificador')}</h1>
      <p>{t('planning.planningPage.comparaHorariosYTerritoriosCon')}</p>
      <a className="button mt-3" href="#plan-alternatives">{t('planning.planningPage.prepararAlternativas')}</a>
    </header>
    <SavedPlans fixture={fixture} />
    <OpenPlan />
    {mocksEnabled && <details className="plan-disclosure"><summary>{t('planning.planningPage.demostracionConDatosSinteticos')}</summary>
      <label>{t('planning.planningPage.escenarioDePrueba')}<select disabled={frozen} value={fixture} onChange={(event) => setParams((current) => { const next = new URLSearchParams(current); next.set('prueba', event.target.value); return next }, { replace: true })}>
        {Object.entries(demoOptions).map(([id, name]) => <option key={id} value={id}>{t(name)}</option>)}
      </select></label>
    </details>}
    <form className="surface plan-editor" noValidate aria-describedby={error ? 'plan-error' : undefined} onSubmit={compare}>
      <fieldset disabled={frozen}>
        <legend><h2 id="plan-alternatives" tabIndex={-1}>{t('planning.planningPage.prepararAlternativas')}</h2></legend>
        <LocalDraftControls key={fixture ?? 'real'} slot={`planner:${fixture ?? 'real'}`}
          value={{ block: snapshot?.forecast_id ?? block, drafts, preferences }}
          restore={(saved) => {
            setBlock(saved.block)
            setDrafts(saved.drafts)
            setPreferences(saved.preferences)
          }} />
        {catalog.isPending && <p role="status">{t('planning.planningPage.cargandoHorariosHistoricos')}</p>}
        {catalog.isError && <><p role="alert">{planningError(catalog.error, t)}</p>
          <button type="button" className="button" onClick={() => void catalog.refetch()}>{t('planning.planningPage.volverAConsultarHorarios')}</button></>}
        {catalog.isSuccess && !blocks.length && <p>{t('planning.planningPage.noHayBloquesHistoricosM03')}</p>}
        {snapshot && <label>{t('planning.planningPage.bloqueHistorico')}<select value={snapshot.forecast_id} onChange={(event) => {
          setBlock(event.target.value)
          setDrafts(drafts.map((draft) => ({ ...draft, from: '', to: '' })))
        }}>
          {blocks.map((item) => <option key={item.forecast_id} value={item.forecast_id}>
            {limaDate(item.valid_from, true)}{' '}{t('planning.planningPage.a')}{' '}{limaDate(item.valid_to, true)} · {item.model}</option>)}
        </select></label>}
        {drafts.map((draft, index) => <fieldset className="plan-alternative" key={draft.id}>
          <legend>{t('planning.planningPage.alternativa')}{' '}{index + 1}</legend>
          <AlternativeForm value={draft} change={(value) => setDrafts(drafts.map((item) => item.id === draft.id ? value : item))} hours={hours} />
          <div className="plan-actions">
            <button type="button" className="button" disabled={drafts.length === 8}
              onClick={() => setDrafts([...drafts, { ...draft, id: crypto.randomUUID() }])}>{t('planning.planningPage.duplicarAlternativa')}{' '}{index + 1}</button>
            {drafts.length > 1 && <button type="button" className="button"
              onClick={() => setDrafts(drafts.filter((item) => item.id !== draft.id))}>{t('planning.planningPage.quitarAlternativa')}{' '}{index + 1}</button>}
          </div>
        </fieldset>)}
        <Preferences preferences={preferences} change={setPreferences} />
        <div className="plan-actions">
          <button type="button" className="button" disabled={drafts.length === 8}
            onClick={() => setDrafts([...drafts, emptyAlternative()])}>{t('planning.planningPage.anadirAlternativa')}</button>
          <button className="button herd-primary" disabled={!hours.length}>{t('planning.planningPage.evaluar')}{' '}{drafts.length === 1 ? t('planning.planningPage.alternativa2') : t('planning.planningPage.alternativas')}</button>
        </div>
      </fieldset>
      {active && <div className="plan-actions"><p role="status">{t('planning.planningPage.evaluandoAlternativas')}</p>
        <button type="button" className="button" onClick={() => running.current?.abort()}>{t('planning.planningPage.cancelarEvaluacion')}</button></div>}
      {cancelled && <p role="status">{t('planning.planningPage.evaluacionCanceladaPuedesRepetirLa')}</p>}
      {error && <p id="plan-error" tabIndex={-1} ref={issue} role="alert">{'detail' in error ? errorText(error.detail, t) : planningError(error.failure, t)}</p>}
    </form>
    {stale && <p role="status">{t('planning.planningPage.elBorradorCambioEvaluaDe')}</p>}
    {evaluation && !stale && !receipt && <section className="surface plan-editor" aria-labelledby="plan-results">
      <h2 ref={resultHeading} tabIndex={-1} id="plan-results">{t('planning.planningPage.resultadosDeLaEvaluacion')}</h2>
      <Results evaluation={evaluation} selected={selected} choose={frozen ? undefined : setSelected} />
      <button className="button herd-primary" disabled={!selected || saving} onClick={() => void persist()}>
        {saving ? t('planning.planningPage.guardando') : saveOperation.current ? t('planning.planningPage.repetirElMismoGuardado') : t('planning.planningPage.guardarAlternativaElegida')}</button>
      {saveOperation.current && !saving && <p role="status">{t('planning.planningPage.guardadoSinConfirmarElReintento')}{' '}{!mocksEnabled && <> <Link to="/ajustes#trabajo-pendiente">{t('planning.planningPage.trabajoPendiente')}</Link></>}
      </p>}
    </section>}
    {receipt && <section className="surface plan-editor">
      <h2>{t('planning.planningPage.planGuardado')}</h2>
      {changedAtSave && <p>{t('planning.planningPage.laEvaluacionGuardadaDifiereDe')}</p>}
      <p role="status">{t('planning.planningPage.identificador')}{' '}{receipt.id}</p>
      <Link className="button" to={{ pathname: '/planificador/' + receipt.id, search: params.toString() }}>{t('planning.planningPage.consultarPlanGuardado')}</Link>
      {changedAtSave && <Results evaluation={receipt.evaluation} />}
    </section>}
  </div>
}

function Saved() {
  const { t } = useLocale()
  const { id = '' } = useParams()
  const [params] = useSearchParams()
  const query = useQuery({ ...savedPlan(id), enabled: uuidV4.test(id) })
  return <div className="planner"><h1>{t('planning.planningPage.planGuardado')}</h1><Link className="button" to={{ pathname: "/planificador", search: params.toString(), hash: "#saved-plans" }}>{t('planning.planningPage.volverAPlanesGuardados')}</Link>
    {!uuidV4.test(id) ? <p role="alert">{t('planning.planningPage.revisaElIdentificadorDelPlan')}</p> : <>
      {query.isPending && <p role="status">{t('planning.planningPage.consultandoPlan')}</p>}
      {query.isError && <><p role="alert">{planningError(query.error, t)}</p><button className="button" onClick={() => void query.refetch()}>{t('planning.planningPage.volverAIntentar')}</button></>}
      {!mocksEnabled && <LocalCopy key={id} slot={`plan:${id}`} value={query.data}>
        {(plan) => <>
          <p>{t('planning.planningPage.planHistorico')}{' '}{plan.id}{' '}{t('planning.planningPage.evaluadoEl')}{' '}{limaDate(plan.evaluated_at)}</p>
          <p>{t('planning.planningPage.laDisponibilidadDelBloqueEn')}</p>
          <Results evaluation={plan.evaluation} />
        </>}
      </LocalCopy>}
      {query.data && <section className="surface plan-editor"><h2>{t('planning.planningPage.evaluacionGuardada')}</h2>
        <p>{t('planning.planningPage.identificador')}{' '}{query.data.id}</p><p>{t('planning.planningPage.evaluadoEl2')}{' '}{limaDate(query.data.evaluated_at)}</p>
        <p>{query.data.snapshot_available ? t('planning.planningPage.elBloqueHistoricoEstaCargado') : t('planning.planningPage.elBloqueHistoricoNoEsta')}
          {' '}{t('planning.planningPage.reproducirElCalculoRequiereLas')}</p>
        <Results evaluation={query.data.evaluation} />
      </section>}
    </>}
  </div>
}

export default function PlanningPage() {
  return <Routes><Route index element={<Planner />} /><Route path=":id" element={<Saved />} /></Routes>
}
