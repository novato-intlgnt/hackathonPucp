import { useLocale } from '../../i18n/LocaleProvider'
import { limaFormatter, type Message } from '../../i18n/runtime'
import { Link } from 'react-router'
import { lazy, Suspense, useEffect, useState, useSyncExternalStore } from 'react'
import { checkFence, loadFence, prepare, removeFence, snapshot, startFence, stopFence, subscribe, verifySavedFence } from './controller'
import type { Fence, Pasture } from './storage'
import type { Polygon } from '../herds/geometry'

const TerritoryMap = lazy(() => import('../herds/TerritoryMap'))
const date = limaFormatter({ dateStyle: 'short', timeStyle: 'medium',})
const messages = {
  waiting: 'geofence.status.waiting',
  inside: 'geofence.status.inside',
  outside: 'geofence.status.outside',
  indeterminate: 'geofence.status.indeterminate',
  entryPending: 'geofence.status.entryPending',
  exitPending: 'geofence.status.exitPending',
  signal: 'geofence.status.signal',
  interrupted: 'geofence.status.interrupted',
} as const
const savedStatus = {
  inactive: 'geofence.saved.inactive', interrupted: 'geofence.saved.interrupted',
  revision: 'geofence.saved.revision', running: 'geofence.saved.running',
} as const satisfies Record<Fence['status'], Message>
const eventText = {
  started: 'geofence.event.started', stopped: 'geofence.event.stopped', interrupted: 'geofence.event.interrupted',
  revision: 'geofence.event.revision', entry: 'geofence.event.entry',
  exit: 'geofence.event.exit', gap: 'geofence.event.gap',
  signal: 'geofence.event.signal', recovered: 'geofence.event.recovered',
  changed: 'geofence.event.changed',
} as const satisfies Record<Fence['events'][number]['type'], Message>
const side = { inside: 'geofence.side.inside', outside: 'geofence.side.outside' } as const

export function GeofenceNotice() {
  const { t } = useLocale()
  const { owner, state, fence } = useSyncExternalStore(subscribe, snapshot)
  if (!owner) return null
  const last = fence?.events.at(-1)
  return <p role="status" className="herd-notice">
    {last?.type === 'entry' || last?.type === 'exit' ? t(eventText[last.type]) + ' · ' : ''}
    {t(messages[state.status])}{' '}
    <Link to="/rebano/pasturas">{t('geofence.geofence.verSupervision')}</Link>
  </p>
}

type Selection = Omit<Pasture, 'geometry'> & { geometry: { type: string } | Polygon; archived_at: string | null }
export function Geofence({ pasture }: { pasture?: Selection }) {
  const { t } = useLocale()
  const { fence, eventPoint, busy, owner, notice, state } = useSyncExternalStore(subscribe, snapshot)
  const [consent, setConsent] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [map, setMap] = useState(false)
  const [expanded, setExpanded] = useState(false)
  const { id, version, archived_at } = pasture ?? {}

  useEffect(() => {
    const verify = () => { void loadFence().then(verifySavedFence) }
    verify()
    window.addEventListener('online', verify)
    return () => window.removeEventListener('online', verify)
  }, [])
  useEffect(() => {
    if (id && version && fence?.pasture.id === id) void checkFence(version, !!archived_at, id)
  }, [id, version, archived_at, fence?.pasture.id])
  useEffect(() => {
    if (owner) setConsent(false)
  }, [owner])

  const latest = fence?.events.at(-1)
  const events = fence?.events.slice(expanded ? 0 : -8).reverse()
  const location = owner ? state.latest : undefined

  return <section className="herd-panel geofence-panel" aria-labelledby="geofence-heading">
    <header className="herd-panel-header"><div>
      <h2 id="geofence-heading">{t('geofence.geofence.supervisionDePastura')}</h2>
      <p>{t('geofence.geofence.supervisaEsteDispositivoConLa')}</p>
    </div></header>
    {notice && <p role="alert" className="herd-notice">{t(notice)}</p>}
    {!fence ? <div className="herd-form-actions">
      {pasture?.geometry.type === 'Polygon' && !pasture.archived_at
        ? <button className="button" disabled={busy} onClick={() => void prepare({
          id: pasture.id, name: pasture.name, version: pasture.version, geometry: pasture.geometry as Polygon,
        })}>{t('geofence.prepare', { name: pasture.name })}</button>
        : <p>{t('geofence.geofence.seleccionaUnaPasturaActivaDel')}</p>}
    </div> : <>
      <h3>{fence.pasture.name}</h3>
      <p>{t('geofence.copy', { revision: fence.pasture.version, date: date.format(fence.createdAt) })}</p>
      <div className="herd-notice" role="status">
        {t(owner ? messages[state.status] : savedStatus[fence.status])}
        {latest && (latest.type === 'entry' || latest.type === 'exit' || latest.type === 'changed')
          && <p>{t(eventText[latest.type])} · {date.format(latest.at)}</p>}
      </div>
      {fence.confirmed && <p>{t('geofence.confirmedSide', { side: t(side[fence.confirmed]) })}</p>}
      {location && <p>{t('geofence.latestPosition', { accuracy: Math.round(location.accuracy), unit: 'm', date: date.format(location.acquiredAt) })}</p>}
      {owner ? <button className="button" onClick={stopFence}>{t('geofence.geofence.detenerSupervision')}</button> : <>
        {(fence.status === 'inactive' || fence.status === 'interrupted') && <>
          <label className="geofence-consent"><input type="checkbox" checked={consent}
            onChange={event => setConsent(event.target.checked)} />
            <span>{t('geofence.geofence.aceptoUsarElGpsEn')}</span>
          </label>
          <button className="button herd-primary" disabled={busy || !consent} onClick={() => void startFence()}>
            {fence.status === 'interrupted' ? t('geofence.geofence.reanudarSupervision') : t('geofence.geofence.iniciarSupervision')}
          </button>
        </>}
        {fence.status !== 'running' && <div className="herd-form-actions">
          {deleting ? <>
            <p>{t('geofence.geofence.seEliminaranLaCopiaY')}</p>
            <button className="button" onClick={() => setDeleting(false)}>{t('geofence.geofence.cancelar')}</button>
            <button className="button" disabled={busy} onClick={() => { void removeFence().then(() => setDeleting(false)) }}>{t('geofence.geofence.confirmarEliminacionLocal')}</button>
          </> : <button className="button" disabled={busy} onClick={() => setDeleting(true)}>{t('geofence.geofence.eliminarCopiaEHistorial')}</button>}
        </div>}
      </>}
      <details className="herd-editor" onToggle={event => setMap(event.currentTarget.open)}>
        <summary>{t('geofence.geofence.verLimiteYUbicacionEn')}</summary>
        {map && <Suspense fallback={<p role="status">{t('geofence.geofence.cargandoMapa')}</p>}>
          <TerritoryMap geometry={fence.pasture.geometry} location={location} eventPoint={eventPoint} />
          {eventPoint && <p>{t('geofence.geofence.elMarcadorOcreUbicaLa')}</p>}
        </Suspense>}
      </details>
      <details className="herd-editor">
        <summary>{t('geofence.history', { count: fence.events.length })}</summary>
        {!events?.length && <p>{t('geofence.geofence.aunNoHayEventosDe')}</p>}
        <ol className="herd-list">{events?.map(event => <li key={event.id}>
          <strong>{t(eventText[event.type])}</strong>
          <p><time dateTime={new Date(event.at).toISOString()}>{date.format(event.at)}</time>
            {event.after && ' · ' + t(side[event.after])}</p>
          {event.evidence?.length && <p>{event.evidence.length === 3 ? t('geofence.geofence.tresLecturasConsecutivasDuranteAl') : t('geofence.geofence.nuevaReferencia')}
            {' '}{t('geofence.latestEvidence', { date: date.format(event.evidence.at(-1)!.acquiredAt) })}
            {' '}{t('geofence.accuracyRange', { min: Math.min(...event.evidence.map(item => item.accuracy)),
              max: Math.max(...event.evidence.map(item => item.accuracy)), unit: 'm' })}</p>}
        </li>)}</ol>
        {fence.events.length > 8 && <button className="button" onClick={() => setExpanded(!expanded)}>
          {expanded ? t('geofence.geofence.verOchoEventosRecientes') : t('geofence.geofence.verTodosLosEventosConservados')}
        </button>}
      </details>
    </>}
  </section>
}
