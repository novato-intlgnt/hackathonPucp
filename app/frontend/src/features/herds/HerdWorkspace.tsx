import { errorText, message } from '../../i18n/runtime'
import { useLocale } from '../../i18n/LocaleProvider'
import { limaFormatter } from '../../i18n/runtime'
import { OutboxError, submitOperation } from '../../app/outbox'
import { LocalDraftControls } from '../../app/local-drafts'
import { lazy, Suspense, useRef, useState, type FormEvent } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, ChevronRight, Footprints, MapPin, Plus, Sprout } from 'lucide-react'
import { Link, NavLink, Route, Routes, useLocation, useMatch, useNavigate, useParams } from 'react-router'
import { ApiError, mocksEnabled } from '../../api/http'
import { domainFailure } from './domain-write'
import { createHerd, herdDetailKey, herdListKey, registration, useHerd, useHerds, uuidV4, validateDraft, type Draft, type Herd, type HerdCreate } from './domain'
import { GeofenceNotice } from '../geofence/Geofence'
import { HerdManagement } from './HerdManagement'
import './herds.css'

const Mobility = lazy(() => import('../mobility/Mobility'))

const Territory = mocksEnabled
  ? lazy(() => import('./Territory').then(({ DemoTerritory }) => ({ default: DemoTerritory })))
  : lazy(() => import('./RealTerritory'))

function useFixture() {
  const { search } = useLocation()
  return mocksEnabled ? new URLSearchParams(search).get('ganaderia') ?? '' : ''
}

function countText(count: number | null, t: ReturnType<typeof useLocale>['t']) {
  return count === null ? t('herds.count.unknown')
    : t(count === 1 ? 'herds.count.animalOne' : 'herds.count.animalOther', { count: count.toLocaleString('es-PE') })
}

function failureText(error: unknown, t: ReturnType<typeof useLocale>['t']) {
  if (error instanceof OutboxError) return errorText(error, t)
  if (error instanceof ApiError) {
    if (error.code === 'id_conflict') return t('herds.error.registrationIdentity')
    if (error.kind === 'network' || error.kind === 'timeout') return t('herds.error.registrationNetwork')
    if (error.status === 404 && error.code === 'not_found') return t('herds.error.registrationMissing')
    if (error.status === 422) return t('herds.error.registrationInvalid')
  }
  return domainFailure(error, t)
}

function HerdList() {
  const { t } = useLocale()
  const [cursors, setCursors] = useState<(string | null)[]>([null])
  const fixture = useFixture()
  const { search } = useLocation()
  const query = useHerds(cursors.at(-1) ?? null, fixture)
  const next = query.data?.next_cursor

  return <section className="herd-panel" aria-labelledby="herd-list-heading">
    <header className="herd-panel-header">
      <div><h2 id="herd-list-heading">{t('herds.herdWorkspace.rebanosRegistrados')}</h2><p>{t('herds.herdWorkspace.consultaElNombreYLa')}</p></div>
      <Link to={{ pathname: 'nuevo', search }} className="button herd-primary"><Plus size={19} aria-hidden="true" />{t('herds.herdWorkspace.registrarRebano')}</Link>
    </header>
    {query.isPending && <p className="herd-feedback" role="status">{t('herds.herdWorkspace.cargandoRebanos')}</p>}
    {query.isError && <div className="herd-feedback"><p role="alert">{failureText(query.error, t)}</p>
      <button className="button" onClick={() => void query.refetch()}>{t('herds.herdWorkspace.volverAIntentar')}</button>
    </div>}
    {query.data?.herds.length === 0 && <div className="herd-feedback">
      <Sprout aria-hidden="true" size={25} /><h3>{cursors.length === 1 ? t('herds.herdWorkspace.aunNoHayRebanos') : t('herds.herdWorkspace.estaPaginaEstaVacia')}</h3>
      <p>{cursors.length === 1 ? t('herds.herdWorkspace.registraUnRebanoParaEmpezar') : t('herds.herdWorkspace.vuelveALaPrimeraPagina')}</p>
    </div>}
    {!!query.data?.herds.length && <ul className="herd-list">
      {query.data.herds.map((herd) => <li key={herd.id}>
        <Link to={{ pathname: herd.id, search }} className="herd-row">
          <span><strong>{herd.name}</strong><span>{countText(herd.head_count, t)}</span></span>
          <ChevronRight size={20} aria-hidden="true" />
        </Link>
      </li>)}
    </ul>}
    {(cursors.length > 1 || next) && <nav aria-label={t('herds.herdWorkspace.paginasDeRebanos')} className="herd-pagination">
      {cursors.length > 1 && <button className="button" onClick={() => setCursors([null])}>{t('herds.herdWorkspace.primeraPagina')}</button>}
      {cursors.length > 1 && <button className="button" onClick={() => setCursors(cursors.slice(0, -1))}>{t('herds.herdWorkspace.anterior')}</button>}
      <span role="status">{t('herds.herdWorkspace.pagina')}{' '}{cursors.length}</span>
      {next && <button className="button" onClick={() => setCursors([...cursors, next])}>{t('herds.herdWorkspace.siguiente')}</button>}
    </nav>}
  </section>
}

function HerdBack() {
  const { t } = useLocale()
  const { search } = useLocation()
  return <Link className="button herd-back" to={{ pathname: '/rebano', search }}><ArrowLeft size={18} aria-hidden="true" />{t('herds.herdWorkspace.volverARebanos')}</Link>
}

function HerdDetail() {
  const { t } = useLocale()
  const { id = '' } = useParams()
  const { state } = useLocation()
  const query = useHerd(id, useFixture())
  const herd = query.data

  return <section className="herd-panel herd-narrow" aria-labelledby="herd-detail-heading">
    <HerdBack />
    <h2 id="herd-detail-heading">{herd?.name ?? t('herds.herdWorkspace.detalleDelRebano')}</h2>
    {state?.created === true && herd && <p role="status" className="herd-notice">{t('herds.herdWorkspace.rebanoRegistrado')}{mocksEnabled ? t('herds.herdWorkspace.enLaSimulacion') : ''}.</p>}
    {!uuidV4.test(id) ? <p role="alert">{t('herds.herdWorkspace.elIdentificadorDelRebanoEs')}</p> : <>
      {query.isPending && <p role="status">{t('herds.herdWorkspace.cargandoDetalle')}</p>}
      {query.isError && <div><p role="alert">{failureText(query.error, t)}</p>
        <button className="button" onClick={() => void query.refetch()}>{t('herds.herdWorkspace.volverAIntentar')}</button>
      </div>}
      {herd && <dl className="herd-facts">
        <div><dt>{t('herds.herdWorkspace.cantidad')}</dt><dd>{countText(herd.head_count, t)}</dd></div>
        <div><dt>{t('herds.herdWorkspace.estado')}</dt><dd>{herd.archived_at ? t('herds.herdWorkspace.archivado') : t('herds.herdWorkspace.activo')}</dd></div>
        <div><dt>{t('herds.herdWorkspace.registro')}</dt><dd><time dateTime={herd.created_at}>{limaFormatter({ dateStyle: 'long',}).format(new Date(herd.created_at))}</time></dd></div>
      </dl>}
      {herd && !mocksEnabled && <HerdManagement key={herd.id} herd={herd} reviewRecord={state?.reviewRecord} refresh={async () => { const result = await query.refetch(); return result.isSuccess ? result.data : undefined }} />}
    </>}
  </section>
}

function HerdForm() {
  const { t } = useLocale()
  const [draft, setDraft] = useState<Draft>({ name: '', count: '' })
  const active = !!useMatch('/rebano/nuevo')
  const activeRef = useRef(active)
  activeRef.current = active
  const [checked, setChecked] = useState(false)
  const [localError, setLocalError] = useState<Error>()
  const [queued, setQueued] = useState(false)
  const attempt = useRef<HerdCreate>(undefined)
  const busy = useRef(false)
  const form = useRef<HTMLFormElement>(null)
  const navigate = useNavigate()
  const { search } = useLocation()
  const fixture = useFixture()
  const client = useQueryClient()
  const mutation = useMutation({
    mutationFn: ({ payload, defer }: { payload: HerdCreate; defer: boolean }) => mocksEnabled
      ? createHerd(payload, fixture)
      : submitOperation<Herd>({ kind: 'herd', body: payload }, defer),
    retry: false, networkMode: 'always',
    onSuccess(herd) {
      if (!herd) {
        setQueued(true)
        attempt.current = undefined
        return
      }
      void client.invalidateQueries({ queryKey: herdDetailKey(herd.id) })
      void client.invalidateQueries({ queryKey: herdListKey })
      setDraft({ name: '', count: '' })
      attempt.current = undefined
      setChecked(false)
      if (activeRef.current) void navigate({ pathname: '/rebano/' + herd.id, search }, { state: { created: true }, replace: true })
    },
    onSettled() { busy.current = false },
  })
  const errors = validateDraft(draft)
  const conflict = mutation.error instanceof ApiError && mutation.error.code === 'id_conflict'
  const rejected = mutation.error instanceof ApiError && mutation.error.status === 422
  const locked = mutation.isPending || (mutation.isError && !conflict && !rejected)

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy.current || queued) return
    setChecked(true)
    if (errors.name || errors.count) {
      form.current?.querySelector<HTMLInputElement>(errors.name ? '#herd-name' : '#herd-count')?.focus()
      return
    }
    if (!attempt.current && !globalThis.crypto?.randomUUID) {
      setLocalError(message('herds.herdWorkspace.localError1'))
      return
    }
    setLocalError(undefined)
    const payload = registration(draft, conflict ? undefined : attempt.current)
    attempt.current = payload
    busy.current = true
    const submitter = (event.nativeEvent as SubmitEvent).submitter
    mutation.mutate({ payload, defer: submitter?.getAttribute('value') === 'later' })
  }

  if (!active) return null
  return <section className="herd-panel herd-narrow" aria-labelledby="herd-form-heading">
    <HerdBack />
    <h2 id="herd-form-heading">{t('herds.herdWorkspace.registrarRebano')}</h2>
    <form ref={form} noValidate onSubmit={submit} className="herd-form">
      <fieldset disabled={locked}>
        <LocalDraftControls slot={`herd:${fixture}`} value={draft} restore={(saved) => {
          attempt.current = undefined
          setChecked(false)
          mutation.reset()
          setDraft(saved)
        }} />
      </fieldset>
      <label htmlFor="herd-name">{t('herds.herdWorkspace.nombreDelRebano')}{' '}<span>{t('herds.herdWorkspace.obligatorio')}</span></label>
      <input id="herd-name" name="name" required value={draft.name} readOnly={locked}
        aria-invalid={checked && !!errors.name} aria-describedby={checked && errors.name ? 'herd-name-error' : undefined}
        onChange={(event) => setDraft({ ...draft, name: event.target.value })} />
      {checked && errors.name && <p role="alert" id="herd-name-error" className="herd-field-error">{errorText(errors.name, t)}</p>}
      <label htmlFor="herd-count">{t('herds.herdWorkspace.cantidadDeAnimales')}{' '}<span>{t('herds.herdWorkspace.opcional')}</span></label>
      <input id="herd-count" name="head_count" inputMode="numeric" value={draft.count} readOnly={locked}
        aria-invalid={checked && !!errors.count} aria-describedby={checked && errors.count ? 'herd-count-help herd-count-error' : 'herd-count-help'}
        onChange={(event) => setDraft({ ...draft, count: event.target.value })} />
      <p id="herd-count-help">{t('herds.herdWorkspace.dejalaEnBlancoSiNo')}</p>
      {checked && errors.count && <p role="alert" id="herd-count-error" className="herd-field-error">{errorText(errors.count, t)}</p>}
      {(mutation.error || localError) && <div className="herd-notice herd-field-error" role="alert">
        {localError ? errorText(localError, t) : failureText(mutation.error, t)}
        {locked && !mutation.isPending && <p>{t('herds.herdWorkspace.conservamosTusDatosParaRepetir')}</p>}
      </div>}
      {!mocksEnabled && (queued || locked) && <p role="status">{queued && t('herds.herdWorkspace.registroGuardadoEnEsteDispositivo')}{t('herds.herdWorkspace.consultaElRegistroEn')}{' '}<Link to="/ajustes#trabajo-pendiente">{t('herds.herdWorkspace.trabajoPendiente')}</Link>.</p>}
      <div className="herd-form-actions">
        <button className="button herd-primary" disabled={mutation.isPending || queued}>
          {mutation.isPending ? t('herds.herdWorkspace.guardando') : conflict ? t('herds.herdWorkspace.registrarConNuevoIdentificador') : locked ? t('herds.herdWorkspace.volverAIntentar') : t('herds.herdWorkspace.guardarRebano')}
        </button>
        {!mocksEnabled && !locked && !queued && !conflict && <button className="button" value="later">{t('herds.herdWorkspace.guardarParaEnviarDespues')}</button>}
        {queued && <button type="button" className="button" onClick={() => {
          setDraft({ name: '', count: '' })
          setChecked(false)
          setQueued(false)
          form.current?.querySelector<HTMLInputElement>('#herd-name')?.focus()
        }}>{t('herds.herdWorkspace.prepararOtroRebano')}</button>}
      </div>
    </form>
  </section>
}

export default function HerdWorkspace() {
  const { t } = useLocale()
  const { search } = useLocation()
  const pastures = useMatch('/rebano/pasturas/*')
  const tabs = new URLSearchParams(search)
  tabs.delete('registro')
  const tabSearch = tabs.toString()
  return <div className="herd-workspace">
    <header className="page-intro herd-intro">
      <h1>{t('herds.herdWorkspace.miRebano')}</h1>
      <p>{t('herds.herdWorkspace.registraTusRebanosYReune')}</p>
    </header>
    <nav className="herd-tabs" aria-label={t('herds.herdWorkspace.gestionGanaderaYTerritorial')}>
      <NavLink to={{ pathname: '/rebano', search: tabSearch }} end><Sprout size={19} aria-hidden="true" />{t('herds.herdWorkspace.rebanos')}</NavLink>
      <NavLink to={{ pathname: '/rebano/pasturas', search: tabSearch }}><MapPin size={19} aria-hidden="true" />{t('herds.herdWorkspace.pasturas')}</NavLink>
      <NavLink to={{ pathname: '/rebano/recorridos', search: tabSearch }}><Footprints size={19} aria-hidden="true" />{t('herds.herdWorkspace.recorridos')}</NavLink>
    </nav>
    {mocksEnabled && <p className="herd-notice">{t('herds.herdWorkspace.simulacionLosDatosDeRebanos')}</p>}
    {!pastures && <GeofenceNotice />}
    <HerdForm />
    <Routes>
      <Route index element={<HerdList key={search} />} />
      <Route path="nuevo" element={null} />
      <Route path="pasturas/*" element={<Suspense fallback={<p role="status">{t('herds.herdWorkspace.cargandoTerritorio')}</p>}><Territory kind="pastures" key="pastures" /></Suspense>} />
      <Route path="recorridos/*" element={<Suspense fallback={<p role="status">{t('herds.herdWorkspace.cargandoTerritorio')}</p>}><Mobility /><Territory kind="routes" key="routes" /></Suspense>} />
      <Route path=":id" element={<HerdDetail />} />
      <Route path="*" element={<><p role="alert">{t('herds.herdWorkspace.estaPaginaDeMiRebano')}</p><HerdBack /></>} />
    </Routes>
  </div>
}
