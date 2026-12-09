import { errorText, message } from '../../i18n/runtime'
import { useLocale } from '../../i18n/LocaleProvider'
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
  const { t } = useLocale()
  const [page, setPage] = useState<Page>()
  const [selected, setSelected] = useState<Summary>()
  const [segments, setSegments] = useState<Position['coordinates'][][]>()
  const [remove, setRemove] = useState(false)
  const [notice, setNotice] = useState<'mobility.remoteObserved.deleted'>()
  const [error, setError] = useState<Error>()
  const [deletions, setDeletions] = useState<string[]>([])
  const [busy, setBusy] = useState(false)
  const current = useRef<AbortController>(null)
  useEffect(() => {
    let alive = true
    void pendingObservedDeletions().then(rows => {
      if (alive) setDeletions(rows.map(row => row.identity))
    }).catch(() => { if (alive) setError(message('mobility.remoteObserved.deletionsError')) })
    return () => { alive = false; current.current?.abort() }
  }, [])

  async function run(action: (signal: AbortSignal) => Promise<void>) {
    if (current.current) return
    const controller = new AbortController()
    current.current = controller
    setBusy(true); setError(undefined); setNotice(undefined)
    try { await action(controller.signal) }
    catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof Error ? failure : message('mobility.remoteObserved.queryError'))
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
          throw message('mobility.remoteObserved.pageMismatch')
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
      setNotice('mobility.remoteObserved.deleted')
    })
  }

  return <section aria-label={t('mobility.remoteObserved.recorridosObservadosEnElServidor')}>
    <h3>{t('mobility.remoteObserved.recorridosConfirmadosPorElServidor')}</h3>
    <button className="button" disabled={busy} onClick={() => list()}>{page ? t('mobility.remoteObserved.actualizarLista') : t('mobility.remoteObserved.consultarServidor')}</button>
    {busy && <p role="status">{t('mobility.remoteObserved.consultandoElServidor')}</p>}
    {error && <p role="alert">{errorText(error, t)}{remove ? t('mobility.remoteObserved.repiteLaEliminacionParaRecuperar') : ''}</p>}
    {deletions.map(id => <p key={id}>{t('mobility.remoteObserved.faltaConfirmarLaEliminacionDe')}{' '}{id}.{' '}
      <button className="button" disabled={busy} onClick={() => deleteRemote(id)}>{t('mobility.remoteObserved.reintentarEliminacion')}</button>
    </p>)}
    {notice && <p role="status">{t(notice)}</p>}
    {page && <ul className="herd-list">{page.sessions.map(session => <li key={session.id}>
      <button className="herd-row" disabled={busy} onClick={() => detail(session)}>
        {new Date(session.started_at).toLocaleString('es-PE', { timeZone: 'America/Lima' })}{' '}{t('mobility.remoteObserved.lima')}{' '}{session.position_count}{' '}{t('mobility.remoteObserved.puntos')}{' '}{localIds.includes(session.id) && t('mobility.remoteObserved.tambienGuardadoEnEsteDispositivo')}
      </button>
    </li>)}</ul>}
    {page?.next_cursor && <button className="button" disabled={busy} onClick={() => list(page.next_cursor!)}>{t('mobility.remoteObserved.siguientePagina')}</button>}
    {selected && <>
      <h4>{t('mobility.remoteObserved.recorridoRecuperadoDelServidor')}</h4>
      {segments && <Suspense fallback={<p role="status">{t('mobility.remoteObserved.cargandoMapa')}</p>}>
        <MobilityMap segments={segments} target={{ coordinates: segments.flat() }} />
      </Suspense>}
      <button className="button" disabled={busy} onClick={() => {
        setSelected(undefined); setSegments(undefined); setRemove(false)
      }}>{t('mobility.remoteObserved.cerrarDetalle')}</button>
      {!remove && <button className="button" disabled={busy} onClick={() => setRemove(true)}>{t('mobility.remoteObserved.eliminarDelServidor')}</button>}
      {remove && <div className="herd-form-actions">
        <p>{t('mobility.remoteObserved.elServidorEliminaraLosPuntos')}</p>
        <button className="button" disabled={busy} onClick={() => setRemove(false)}>{t('mobility.remoteObserved.conservarEnElServidor')}</button>
        <button className="button" disabled={busy} onClick={() => deleteRemote(selected.id)}>{t('mobility.remoteObserved.confirmarEliminacionDelServidor')}</button>
      </div>}
    </>}
  </section>
}
