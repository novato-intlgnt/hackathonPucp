import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { domainUrl, request } from '../../api/http'
import { deleteObserved, observedPath, pendingObservedDeletions } from './observed-outbox'
import type { Position } from './position'

const MobilityMap = lazy(() => import('./MobilityMap'))
type Summary = { id: string; started_at: string; position_count: number }
type Page = { sessions: Summary[]; next_cursor: string | null }
type Detail = {
  session: Summary
  positions: { segment_id: string; coordinates: Position['coordinates'] }[]
  next_offset: number | null
}

export default function RemoteObserved({ localIds }: { localIds: string[] }) {
  const [page, setPage] = useState<Page>()
  const [selected, setSelected] = useState<Summary>()
  const [segments, setSegments] = useState<Position['coordinates'][][]>()
  const [remove, setRemove] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [deletions, setDeletions] = useState<string[]>([])
  const [busy, setBusy] = useState(false)
  const current = useRef<AbortController>(null)
  useEffect(() => {
    let alive = true
    void pendingObservedDeletions().then(rows => {
      if (alive) setDeletions(rows.map(row => row.identity))
    }).catch(() => { if (alive) setError('No se pudieron consultar las eliminaciones pendientes.') })
    return () => { alive = false; current.current?.abort() }
  }, [])

  async function run(action: (signal: AbortSignal) => Promise<void>) {
    if (current.current) return
    const controller = new AbortController()
    current.current = controller
    setBusy(true); setError(''); setNotice('')
    try { await action(controller.signal) }
    catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof Error ? failure.message : 'No se completó la consulta.')
    } finally { current.current = null; setBusy(false) }
  }

  function list(after?: string) {
    void run(async signal => setPage(await request<Page>(observedPath, {
      urlFor: domainUrl, signal, query: { limit: 20, ...(after ? { after } : {}) },
    })))
  }

  function detail(session: Summary) {
    void run(async signal => {
      setSelected(session); setSegments(undefined); setRemove(false)
      const lines = new Map<string, Position['coordinates'][]>()
      let offset: number | null = 0
      while (offset !== null) {
        const result: Detail = await request<Detail>(observedPath + '/' + session.id, {
          urlFor: domainUrl, signal, query: { offset, limit: 500 },
        })
        if (result.session.id !== session.id || result.positions.length > 500 ||
          (result.next_offset !== null && (result.next_offset <= offset || result.next_offset >= 6000)))
          throw new Error('La página recibida no corresponde al recorrido.')
        for (const point of result.positions) {
          const line = lines.get(point.segment_id)
          if (line) line.push(point.coordinates)
          else lines.set(point.segment_id, [point.coordinates])
        }
        offset = result.next_offset
      }
      setSegments([...lines.values()])
    })
  }

  function deleteRemote(id: string) {
    void run(async signal => {
      try { await deleteObserved(id, signal) }
      finally { setDeletions((await pendingObservedDeletions()).map(row => row.identity)) }
      setPage(value => value && ({ ...value, sessions: value.sessions.filter(item => item.id !== id) }))
      setSelected(undefined); setSegments(undefined); setRemove(false)
      setNotice('Eliminado del servidor. Si existe una copia en este dispositivo, permanece disponible.')
    })
  }

  return <section aria-label="Recorridos observados en el servidor">
    <h3>Recorridos confirmados por el servidor</h3>
    <button className="button" disabled={busy} onClick={() => list()}>{page ? 'Actualizar lista' : 'Consultar servidor'}</button>
    {busy && <p role="status">Consultando el servidor…</p>}
    {error && <p role="alert">{error}{remove ? ' Repite la eliminación para recuperar la confirmación.' : ''}</p>}
    {deletions.map(id => <p key={id}>Falta confirmar la eliminación de {id}.{' '}
      <button className="button" disabled={busy} onClick={() => deleteRemote(id)}>Reintentar eliminación</button>
    </p>)}
    {notice && <p role="status">{notice}</p>}
    {page && <ul className="herd-list">{page.sessions.map(session => <li key={session.id}>
      <button className="herd-row" disabled={busy} onClick={() => detail(session)}>
        {new Date(session.started_at).toLocaleString('es-PE', { timeZone: 'America/Lima' })} (Lima) · {session.position_count} puntos
        {localIds.includes(session.id) && ' · También guardado en este dispositivo'}
      </button>
    </li>)}</ul>}
    {page?.next_cursor && <button className="button" disabled={busy} onClick={() => list(page.next_cursor!)}>Siguiente página</button>}
    {selected && <>
      <h4>Recorrido recuperado del servidor</h4>
      {segments && <Suspense fallback={<p role="status">Cargando mapa…</p>}>
        <MobilityMap segments={segments} target={{ coordinates: segments.flat() }} />
      </Suspense>}
      <button className="button" disabled={busy} onClick={() => {
        setSelected(undefined); setSegments(undefined); setRemove(false)
      }}>Cerrar detalle</button>
      {!remove && <button className="button" disabled={busy} onClick={() => setRemove(true)}>Eliminar del servidor…</button>}
      {remove && <div className="herd-form-actions">
        <p>El servidor eliminará los puntos y conservará una marca de eliminación. Las copias locales y respaldos se administran aparte.</p>
        <button className="button" disabled={busy} onClick={() => setRemove(false)}>Conservar en el servidor</button>
        <button className="button" disabled={busy} onClick={() => deleteRemote(selected.id)}>Confirmar eliminación del servidor</button>
      </div>}
    </>}
  </section>
}
