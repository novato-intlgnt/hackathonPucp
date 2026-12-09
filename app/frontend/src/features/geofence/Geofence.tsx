import { limaFormatter } from '../../i18n/runtime'
import { Link } from 'react-router'
import { lazy, Suspense, useEffect, useState, useSyncExternalStore } from 'react'
import { checkFence, loadFence, prepare, removeFence, snapshot, startFence, stopFence, subscribe, verifySavedFence } from './controller'
import type { Fence, Pasture } from './storage'
import type { Polygon } from '../herds/geometry'

const TerritoryMap = lazy(() => import('../herds/TerritoryMap'))
const date = limaFormatter({ dateStyle: 'short', timeStyle: 'medium',})
const messages = {
  waiting: 'Esperando la ubicación del dispositivo.',
  inside: 'El dispositivo está dentro de la pastura.',
  outside: 'El dispositivo está fuera de la pastura.',
  indeterminate: 'La ubicación es indeterminada respecto al límite.',
  entryPending: 'Posible entrada. Esperando más posiciones.',
  exitPending: 'Posible salida. Esperando más posiciones.',
  signal: 'La señal GPS es insuficiente.',
  interrupted: 'Supervisión interrumpida. Esperando una nueva referencia.',
}
const eventText: Record<Fence['events'][number]['type'], string> = {
  started: 'Supervisión iniciada', stopped: 'Supervisión detenida', interrupted: 'Supervisión interrumpida',
  revision: 'Revisión territorial incompatible', entry: 'Entrada del dispositivo confirmada',
  exit: 'Salida del dispositivo confirmada', gap: 'Salto o intervalo sin posiciones utilizables',
  signal: 'Señal GPS insuficiente', recovered: 'Referencia territorial recuperada',
  changed: 'Cambio observado después de una interrupción',
}
const side = { inside: 'Dentro', outside: 'Fuera' }

export function GeofenceNotice() {
  const { owner, state, fence } = useSyncExternalStore(subscribe, snapshot)
  if (!owner) return null
  const last = fence?.events.at(-1)
  return <p role="status" className="herd-notice">
    {last?.type === 'entry' || last?.type === 'exit' ? eventText[last.type] + ' · ' : ''}
    {messages[state.status]}{' '}
    <Link to="/rebano/pasturas">Ver supervisión</Link>
  </p>
}

type Selection = Omit<Pasture, 'geometry'> & { geometry: { type: string } | Polygon; archived_at: string | null }
export function Geofence({ pasture }: { pasture?: Selection }) {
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
      <h2 id="geofence-heading">Supervisión de pastura</h2>
      <p>Supervisa este dispositivo con la aplicación visible. Puedes usar el límite guardado sin conexión.</p>
    </div></header>
    {notice && <p role="alert" className="herd-notice">{notice}</p>}
    {!fence ? <div className="herd-form-actions">
      {pasture?.geometry.type === 'Polygon' && !pasture.archived_at
        ? <button className="button" disabled={busy} onClick={() => void prepare({
          id: pasture.id, name: pasture.name, version: pasture.version, geometry: pasture.geometry as Polygon,
        })}>Preparar copia offline de {pasture.name}</button>
        : <p>Selecciona una pastura activa del listado para preparar su límite.</p>}
    </div> : <>
      <h3>{fence.pasture.name}</h3>
      <p>Copia local de la revisión {fence.pasture.version} · {date.format(fence.createdAt)}</p>
      <div className="herd-notice" role="status">
        {owner ? messages[state.status] : {
          inactive: 'Supervisión inactiva.',
          interrupted: 'Supervisión interrumpida. Puedes reanudar con una nueva referencia.',
          revision: 'La revisión guardada ya no coincide con el registro. Revisa la pastura y prepara una copia nueva.',
          running: 'Supervisión abierta en otra pestaña.',
        }[fence.status]}
        {latest && (latest.type === 'entry' || latest.type === 'exit' || latest.type === 'changed')
          && <p>{eventText[latest.type]} · {date.format(latest.at)}</p>}
      </div>
      {fence.confirmed && <p>Último estado territorial confirmado: {side[fence.confirmed]}.</p>}
      {location && <p>Última lectura admitida · precisión {Math.round(location.accuracy)} m · {date.format(location.acquiredAt)}</p>}
      {owner ? <button className="button" onClick={stopFence}>Detener supervisión</button> : <>
        {(fence.status === 'inactive' || fence.status === 'interrupted') && <>
          <label className="geofence-consent"><input type="checkbox" checked={consent}
            onChange={event => setConsent(event.target.checked)} />
            <span>Acepto usar el GPS en primer plano. Los avisos guardan hora y precisión de las lecturas que los respaldan. Guardar un recorrido es una acción aparte.</span>
          </label>
          <button className="button herd-primary" disabled={busy || !consent} onClick={() => void startFence()}>
            {fence.status === 'interrupted' ? 'Reanudar supervisión' : 'Iniciar supervisión'}
          </button>
        </>}
        {fence.status !== 'running' && <div className="herd-form-actions">
          {deleting ? <>
            <p>Se eliminarán la copia y su historial territorial de este navegador. Los recorridos se gestionan en su propia sección.</p>
            <button className="button" onClick={() => setDeleting(false)}>Cancelar</button>
            <button className="button" disabled={busy} onClick={() => { void removeFence().then(() => setDeleting(false)) }}>Confirmar eliminación local</button>
          </> : <button className="button" disabled={busy} onClick={() => setDeleting(true)}>Eliminar copia e historial</button>}
        </div>}
      </>}
      <details className="herd-editor" onToggle={event => setMap(event.currentTarget.open)}>
        <summary>Ver límite y ubicación en el mapa</summary>
        {map && <Suspense fallback={<p role="status">Cargando mapa…</p>}>
          <TerritoryMap geometry={fence.pasture.geometry} location={location} eventPoint={eventPoint} />
          {eventPoint && <p>El marcador ocre ubica la lectura del último cambio registrado en esta supervisión.</p>}
        </Suspense>}
      </details>
      <details className="herd-editor">
        <summary>Historial local ({fence.events.length})</summary>
        {!events?.length && <p>Aún no hay eventos de supervisión.</p>}
        <ol className="herd-list">{events?.map(event => <li key={event.id}>
          <strong>{eventText[event.type]}</strong>
          <p><time dateTime={new Date(event.at).toISOString()}>{date.format(event.at)}</time>
            {event.after && ' · ' + side[event.after]}</p>
          {event.evidence?.length && <p>{event.evidence.length === 3 ? 'Tres lecturas consecutivas durante al menos 10 segundos.' : 'Nueva referencia.'}
            {' '}Última lectura {date.format(event.evidence.at(-1)!.acquiredAt)}.
            {' '}Precisión de {Math.min(...event.evidence.map(item => item.accuracy))} a {Math.max(...event.evidence.map(item => item.accuracy))} m.</p>}
        </li>)}</ol>
        {fence.events.length > 8 && <button className="button" onClick={() => setExpanded(!expanded)}>
          {expanded ? 'Ver ocho eventos recientes' : 'Ver todos los eventos conservados'}
        </button>}
      </details>
    </>}
  </section>
}
