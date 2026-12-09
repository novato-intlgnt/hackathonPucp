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

function countText(count: number | null) {
  return count === null ? 'Cantidad desconocida' : count.toLocaleString('es-PE') + ' animales'
}

function failureText(error: unknown) {
  if (error instanceof OutboxError) return error.message
  if (error instanceof ApiError) {
    if (error.code === 'id_conflict') return 'El identificador ya pertenece a otro registro. Puedes conservar estos datos y generar un identificador nuevo.'
    if (error.kind === 'network' || error.kind === 'timeout') return 'No pudimos conectar con el servicio de rebaños. Revisa la conexión y vuelve a intentar.'
    if (error.status === 404 && error.code === 'not_found') return 'No encontramos ese rebaño.'
    if (error.status === 422) return 'El servicio rechazó los datos. Revisa el nombre y la cantidad.'
  }
  return domainFailure(error)
}

function HerdList() {
  const [cursors, setCursors] = useState<(string | null)[]>([null])
  const fixture = useFixture()
  const { search } = useLocation()
  const query = useHerds(cursors.at(-1) ?? null, fixture)
  const next = query.data?.next_cursor

  return <section className="herd-panel" aria-labelledby="herd-list-heading">
    <header className="herd-panel-header">
      <div><h2 id="herd-list-heading">Rebaños registrados</h2><p>Consulta el nombre y la cantidad de cada rebaño.</p></div>
      <Link to={{ pathname: 'nuevo', search }} className="button herd-primary"><Plus size={19} aria-hidden="true" />Registrar rebaño</Link>
    </header>
    {query.isPending && <p className="herd-feedback" role="status">Cargando rebaños…</p>}
    {query.isError && <div className="herd-feedback"><p role="alert">{failureText(query.error)}</p>
      <button className="button" onClick={() => void query.refetch()}>Volver a intentar</button>
    </div>}
    {query.data?.herds.length === 0 && <div className="herd-feedback">
      <Sprout aria-hidden="true" size={25} /><h3>{cursors.length === 1 ? 'Aún no hay rebaños' : 'Esta página está vacía'}</h3>
      <p>{cursors.length === 1 ? 'Registra un rebaño para empezar.' : 'Vuelve a la primera página para actualizar el listado.'}</p>
    </div>}
    {!!query.data?.herds.length && <ul className="herd-list">
      {query.data.herds.map((herd) => <li key={herd.id}>
        <Link to={{ pathname: herd.id, search }} className="herd-row">
          <span><strong>{herd.name}</strong><span>{countText(herd.head_count)}</span></span>
          <ChevronRight size={20} aria-hidden="true" />
        </Link>
      </li>)}
    </ul>}
    {(cursors.length > 1 || next) && <nav aria-label="Páginas de rebaños" className="herd-pagination">
      {cursors.length > 1 && <button className="button" onClick={() => setCursors([null])}>Primera página</button>}
      {cursors.length > 1 && <button className="button" onClick={() => setCursors(cursors.slice(0, -1))}>Anterior</button>}
      <span role="status">Página {cursors.length}</span>
      {next && <button className="button" onClick={() => setCursors([...cursors, next])}>Siguiente</button>}
    </nav>}
  </section>
}

function HerdBack() {
  const { search } = useLocation()
  return <Link className="button herd-back" to={{ pathname: '/rebano', search }}><ArrowLeft size={18} aria-hidden="true" />Volver a rebaños</Link>
}

function HerdDetail() {
  const { id = '' } = useParams()
  const { state } = useLocation()
  const query = useHerd(id, useFixture())
  const herd = query.data

  return <section className="herd-panel herd-narrow" aria-labelledby="herd-detail-heading">
    <HerdBack />
    <h2 id="herd-detail-heading">{herd?.name ?? 'Detalle del rebaño'}</h2>
    {state?.created === true && herd && <p role="status" className="herd-notice">Rebaño registrado{mocksEnabled ? ' en la simulación' : ''}.</p>}
    {!uuidV4.test(id) ? <p role="alert">El identificador del rebaño es inválido.</p> : <>
      {query.isPending && <p role="status">Cargando detalle…</p>}
      {query.isError && <div><p role="alert">{failureText(query.error)}</p>
        <button className="button" onClick={() => void query.refetch()}>Volver a intentar</button>
      </div>}
      {herd && <dl className="herd-facts">
        <div><dt>Cantidad</dt><dd>{countText(herd.head_count)}</dd></div>
        <div><dt>Estado</dt><dd>{herd.archived_at ? 'Archivado' : 'Activo'}</dd></div>
        <div><dt>Registro</dt><dd><time dateTime={herd.created_at}>{limaFormatter({ dateStyle: 'long',}).format(new Date(herd.created_at))}</time></dd></div>
      </dl>}
      {herd && !mocksEnabled && <HerdManagement key={herd.id} herd={herd} reviewRecord={state?.reviewRecord} refresh={async () => { const result = await query.refetch(); return result.isSuccess ? result.data : undefined }} />}
    </>}
  </section>
}

function HerdForm() {
  const [draft, setDraft] = useState<Draft>({ name: '', count: '' })
  const active = !!useMatch('/rebano/nuevo')
  const activeRef = useRef(active)
  activeRef.current = active
  const [checked, setChecked] = useState(false)
  const [localError, setLocalError] = useState('')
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
      setLocalError('Abre la aplicación en localhost o HTTPS para generar el identificador del rebaño.')
      return
    }
    setLocalError('')
    const payload = registration(draft, conflict ? undefined : attempt.current)
    attempt.current = payload
    busy.current = true
    const submitter = (event.nativeEvent as SubmitEvent).submitter
    mutation.mutate({ payload, defer: submitter?.getAttribute('value') === 'later' })
  }

  if (!active) return null
  return <section className="herd-panel herd-narrow" aria-labelledby="herd-form-heading">
    <HerdBack />
    <h2 id="herd-form-heading">Registrar rebaño</h2>
    <form ref={form} noValidate onSubmit={submit} className="herd-form">
      <fieldset disabled={locked}>
        <LocalDraftControls slot={`herd:${fixture}`} value={draft} restore={(saved) => {
          attempt.current = undefined
          setChecked(false)
          mutation.reset()
          setDraft(saved)
        }} />
      </fieldset>
      <label htmlFor="herd-name">Nombre del rebaño <span>· obligatorio</span></label>
      <input id="herd-name" name="name" required value={draft.name} readOnly={locked}
        aria-invalid={checked && !!errors.name} aria-describedby={checked && errors.name ? 'herd-name-error' : undefined}
        onChange={(event) => setDraft({ ...draft, name: event.target.value })} />
      {checked && errors.name && <p role="alert" id="herd-name-error" className="herd-field-error">{errors.name}</p>}
      <label htmlFor="herd-count">Cantidad de animales <span>· opcional</span></label>
      <input id="herd-count" name="head_count" inputMode="numeric" value={draft.count} readOnly={locked}
        aria-invalid={checked && !!errors.count} aria-describedby={checked && errors.count ? 'herd-count-help herd-count-error' : 'herd-count-help'}
        onChange={(event) => setDraft({ ...draft, count: event.target.value })} />
      <p id="herd-count-help">Déjala en blanco si no sabes la cantidad. Escribe 0 si el rebaño está vacío.</p>
      {checked && errors.count && <p role="alert" id="herd-count-error" className="herd-field-error">{errors.count}</p>}
      {(mutation.error || localError) && <div className="herd-notice herd-field-error" role="alert">
        {localError || failureText(mutation.error)}
        {locked && !mutation.isPending && <p>Conservamos tus datos para repetir el mismo registro.</p>}
      </div>}
      {!mocksEnabled && (queued || locked) && <p role="status">{queued && 'Registro guardado en este dispositivo. '}Consulta el registro en <Link to="/ajustes#trabajo-pendiente">Trabajo pendiente</Link>.</p>}
      <div className="herd-form-actions">
        <button className="button herd-primary" disabled={mutation.isPending || queued}>
          {mutation.isPending ? 'Guardando…' : conflict ? 'Registrar con nuevo identificador' : locked ? 'Volver a intentar' : 'Guardar rebaño'}
        </button>
        {!mocksEnabled && !locked && !queued && !conflict && <button className="button" value="later">Guardar para enviar después</button>}
        {queued && <button type="button" className="button" onClick={() => {
          setDraft({ name: '', count: '' })
          setChecked(false)
          setQueued(false)
          form.current?.querySelector<HTMLInputElement>('#herd-name')?.focus()
        }}>Preparar otro rebaño</button>}
      </div>
    </form>
  </section>
}

export default function HerdWorkspace() {
  const { search } = useLocation()
  const pastures = useMatch('/rebano/pasturas/*')
  const tabs = new URLSearchParams(search)
  tabs.delete('registro')
  const tabSearch = tabs.toString()
  return <div className="herd-workspace">
    <header className="page-intro herd-intro">
      <h1>Mi rebaño</h1>
      <p>Registra tus rebaños y reúne tus referencias de pastoreo.</p>
    </header>
    <nav className="herd-tabs" aria-label="Gestión ganadera y territorial">
      <NavLink to={{ pathname: '/rebano', search: tabSearch }} end><Sprout size={19} aria-hidden="true" />Rebaños</NavLink>
      <NavLink to={{ pathname: '/rebano/pasturas', search: tabSearch }}><MapPin size={19} aria-hidden="true" />Pasturas</NavLink>
      <NavLink to={{ pathname: '/rebano/recorridos', search: tabSearch }}><Footprints size={19} aria-hidden="true" />Recorridos</NavLink>
    </nav>
    {mocksEnabled && <p className="herd-notice">Simulación · los datos de rebaños se guardan en memoria.</p>}
    {!pastures && <GeofenceNotice />}
    <HerdForm />
    <Routes>
      <Route index element={<HerdList key={search} />} />
      <Route path="nuevo" element={null} />
      <Route path="pasturas/*" element={<Suspense fallback={<p role="status">Cargando territorio…</p>}><Territory kind="pastures" key="pastures" /></Suspense>} />
      <Route path="recorridos/*" element={<Suspense fallback={<p role="status">Cargando territorio…</p>}><Mobility /><Territory kind="routes" key="routes" /></Suspense>} />
      <Route path=":id" element={<HerdDetail />} />
      <Route path="*" element={<><p role="alert">Esta página de Mi rebaño no existe.</p><HerdBack /></>} />
    </Routes>
  </div>
}
