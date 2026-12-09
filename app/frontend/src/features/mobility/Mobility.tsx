import { errorText } from '../../i18n/runtime'
import { useLocale } from '../../i18n/LocaleProvider'
import { limaFormatter, peruvianNumber, type Message } from '../../i18n/runtime'
import { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { OutboxError } from '../../app/outbox'
import { LocalDatabaseBlocked } from '../../app/local-db'
import { mocksEnabled } from '../../api/http'
import { subscribePosition } from './acquisition'
import { gapMs, pointLimit, position, positionOptions, sampleSegment, sessionLimit, trace, type Position, type Sample } from './position'
import { appendPoint, listSessions, sessionPoints, storeSession, type Session } from './storage'
import { removeLocalObserved } from './observed-outbox'
import ObservedSync from './ObservedSync'
import RemoteObserved from './RemoteObserved'
import type { MapTarget } from './MobilityMap'

const MobilityMap = lazy(() => import('./MobilityMap'))
const labels = { active: 'mobility.session.active', paused: 'mobility.session.paused',
  interrupted: 'mobility.session.interrupted', finished: 'mobility.session.finished', saved: 'mobility.session.saved' } as const
const errors = { 1: 'mobility.status.denied', 2: 'mobility.status.failed', 3: 'mobility.status.timeout' } as const
type Status = Extract<Message, `mobility.status.${string}`>
type Notice = { key: Extract<Message, `mobility.notice.${string}`> | Status } | { detail: Error }
const date = limaFormatter({ dateStyle: 'short', timeStyle: 'medium',})
const decimal = peruvianNumber({ maximumFractionDigits: 1 })
const minutes = (ms: number) => decimal.format(ms / 60_000)
const whole = peruvianNumber({ maximumFractionDigits: 0 })
const plural = new Intl.PluralRules('es-PE')

function storageError(error: unknown): Notice {
  if (error instanceof LocalDatabaseBlocked || error instanceof OutboxError) return { detail: error }
  return { key: error instanceof DOMException && error.name === 'QuotaExceededError' ? 'mobility.notice.quota' : 'mobility.notice.storage' }
}

export default function Mobility() {
  const { t } = useLocale()
  const available = isSecureContext && !!navigator.geolocation
  const [location, setLocation] = useState<Position>()
  const [status, setStatus] = useState<Status>(available ? 'mobility.status.idle' : 'mobility.status.unavailable')
  const [pending, setPending] = useState(false)
  const [notice, setNotice] = useState<Notice>()
  const [ready, setReady] = useState(false)
  const [busy, setBusy] = useState(false)
  const [sessions, setSessions] = useState<Session[]>([])
  const [selected, setSelected] = useState<Session>()
  const [samples, setSamples] = useState<Sample[]>([])
  const [target, setTarget] = useState<MapTarget>()
  const [remove, setRemove] = useState(false)
  const [clock, setClock] = useState(Date.now)
  const model = useMemo(() => trace(samples), [samples])
  const alive = useRef(false)
  const writes = useRef<Promise<void>>(Promise.resolve())
  const operating = useRef(false)
  const watch = useRef<() => void>(undefined)
  const title = useRef<HTMLHeadingElement>(null)
  const stop = useRef<() => void>(() => {})

  useEffect(() => {
    alive.current = true
    let cancelled = false
    let release: () => void
    const open = new Promise<void>(resolve => { release = resolve })
    if (!navigator.locks) setNotice({ key: 'mobility.notice.noLocks' })
    else queueMicrotask(() => {
      if (cancelled) return
      void navigator.locks.request('pastoreo-mobility-' + (mocksEnabled ? 'demo' : 'real'), { ifAvailable: true }, async lock => {
        if (cancelled) return
        if (!lock) { setNotice({ key: 'mobility.notice.locked' }); return }
        const entries = await listSessions()
        if (cancelled) return
        setSessions(entries.map<Session>(entry => entry.state === 'active' ? { ...entry, state: 'interrupted' } : entry)
          .sort((a, b) => b.startedAt - a.startedAt))
        setReady(true)
        await open
        await writes.current
      }).catch(error => { if (!cancelled) setNotice(storageError(error)) })
    })
    return () => {
      cancelled = true
      alive.current = false
      stop.current()
      release()
    }
  }, [])

  useEffect(() => {
    if (!location) return
    const expiry = location.acquiredAt + 30_001 - Date.now()
    if (expiry > 0) {
      const timer = window.setTimeout(() => setClock(Date.now()), expiry)
      return () => window.clearTimeout(timer)
    }
  }, [location])

  useEffect(() => {
    if (selected && !document.hidden) title.current?.focus({ preventScroll: true })
  }, [selected])

  function show(point: Position) {
    setClock(Date.now())
    setLocation(point)
    setStatus('mobility.status.available')
  }

  function center(point: Position) {
    setTarget({ coordinates: [point.coordinates], accuracy: point.accuracy })
  }

  function locate() {
    setPending(true)
    setLocation(undefined)
    setStatus('mobility.status.searching')
    navigator.geolocation.getCurrentPosition(fix => {
      if (!alive.current) return
      const point = position(fix)
      setPending(false)
      if (!point) { setStatus('mobility.status.invalid'); return }
      show(point)
      if (point.quality !== 'stale') center(point)
    }, error => {
      if (!alive.current) return
      setPending(false)
      setStatus(errors[error.code as keyof typeof errors] ?? errors[2])
    }, positionOptions)
  }

  function perform(action: () => Promise<void>) {
    if (operating.current) return
    operating.current = true
    setBusy(true)
    setNotice(undefined)
    writes.current = writes.current.then(action).catch(error => { if (alive.current) setNotice(storageError(error)) }).finally(() => {
      operating.current = false
      if (alive.current) setBusy(false)
    })
  }

  function replace(session: Session) {
    if (!alive.current) return
    setSelected(session)
    setSessions(entries => [session, ...entries.filter(entry => entry.sessionId !== session.sessionId)])
  }

  function change(state: Session['state']) {
    if (operating.current) return
    if (state === 'active' && (!available || document.hidden)) return
    stop.current()
    perform(async () => {
      const now = Date.now()
      const session: Session = selected ? {
        ...selected, state, changedAt: now, finishedAt: state === 'finished' ? now : selected.finishedAt, segment: (samples.at(-1)?.segment ?? selected.segment) + Number(state === 'active'),
        pausedMs: selected.pausedMs + (selected.state === 'paused' ? Math.max(0, now - selected.changedAt) : 0),
      } : { schema: 1, sessionId: crypto.randomUUID(), acquiredAt: 0, startedAt: now, changedAt: now, pausedMs: 0, state, segment: 0 }
      try { await storeSession(session) }
      catch (error) {
        if (selected?.state === 'active') replace({ ...selected, state: 'interrupted' })
        throw error
      }
      replace(session)
      if (state === 'active') setRemove(false)
    })
  }

  useEffect(() => {
    if (selected?.state !== 'active') return
    const session = selected
    let previous = samples.at(-1)
    let count = samples.length
    let segment = session.segment
    let stopped = false
    let saving = false
    const close = () => {
      stopped = true
      window.clearTimeout(timer)
      watch.current?.()
      watch.current = undefined
    }
    const interrupt = (message: Notice) => {
      close()
      const next: Session = { ...session, state: 'interrupted', changedAt: Date.now(), segment }
      replace(next)
      setNotice(message)
      writes.current = writes.current.then(async () => { await storeSession(next) })
        .catch(error => { if (alive.current) setNotice(storageError(error)) })
    }
    const hidden = () => { if (!stopped && document.hidden) interrupt({ key: 'mobility.notice.hidden' }) }
    let timer = window.setTimeout(() => interrupt({ key: 'mobility.notice.gap' }), gapMs)
    stop.current = close
    document.addEventListener('visibilitychange', hidden)
    const pagehide = () => { if (!stopped) interrupt({ key: 'mobility.notice.pagehide' }) }
    window.addEventListener('pagehide', pagehide)
    if (document.hidden) hidden()
    else {
      setStatus('mobility.status.searching')
      watch.current = subscribePosition({ sessionId: session.sessionId, fix: point => {
        if (stopped || document.hidden || saving) return
        if (!point) { setStatus('mobility.status.invalid'); return }
        if (!previous || point.acquiredAt > previous.acquiredAt) show(point)
        if (previous && point.acquiredAt <= previous.acquiredAt) return
        const next = sampleSegment(point, previous, segment)
        if (next === undefined) return
        const sample: Sample = { ...point, sessionId: session.sessionId, segment: next }
        saving = true
        writes.current = writes.current.then(async () => {
          try { await appendPoint(sample) }
          catch (error) { if (!stopped) interrupt(storageError(error)); return }
          previous = sample
          count += 1
          segment = next
          if (alive.current) {
            setSamples(points => [...points, sample])
            if (count === 1) center(sample)
          }
          if (stopped) return
          if (count >= pointLimit) { interrupt({ key: 'mobility.notice.pointLimit' }); return }
          window.clearTimeout(timer)
          timer = window.setTimeout(() => interrupt({ key: 'mobility.notice.gap' }), gapMs)
        }).finally(() => { saving = false })
      }, error: error => {
        if (stopped) return
        const message = errors[error.code as keyof typeof errors] ?? errors[2]
        setStatus(message)
        interrupt({ key: message })
      } })
    }
    return () => {
      close()
      document.removeEventListener('visibilitychange', hidden)
      window.removeEventListener('pagehide', pagehide)
    }
    // Capture the committed samples when entering a new segment.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selected])

  const stale = location && (location.quality === 'stale' || clock - location.acquiredAt > 30_000)
  const active = selected?.state === 'active'
  const reviewing = selected?.state === 'finished' || selected?.state === 'saved'
  return <section className="herd-panel mobility-panel" aria-labelledby="mobility-heading">
    <h2 id="mobility-heading">{t('mobility.mobility.ubicacionYRecorridoObservado')}</h2>
    <p>{t('mobility.mobility.miUbicacionMuestraUnaLectura')}</p>
    <div className="herd-form-actions">
      <button className="button" disabled={!available || pending || active} onClick={locate}>{t('mobility.mobility.miUbicacion')}</button>
      {location && !stale && <button className="button" onClick={() => center(location)}>{t('mobility.mobility.centrarUbicacion')}</button>}
    </div>
    <p role="status">{t(status)}{stale ? ' ' + t('mobility.mobility.posicionAntigua') : location?.quality === 'uncertain' ? ' ' + t('mobility.mobility.precisionInsuficienteParaElRecorrido') : ''}</p>
    {location && <p>{t('mobility.mobility.radioDePrecisionEstimado')}{' '}{Math.round(location.accuracy)}{' '}{t('mobility.mobility.m')}{' '}{date.format(location.acquiredAt)}{' '}{t('mobility.mobility.lima')}{' '}{' '}{location.coordinates[1].toFixed(5)}, {location.coordinates[0].toFixed(5)}</p>}
    {notice && <p role="alert" className="herd-notice">{'key' in notice ? t(notice.key) : errorText(notice.detail, t)}</p>}
    {(location || samples.length > 0) && <Suspense fallback={<p role="status">{t('mobility.mobility.cargandoMapa')}</p>}>
      <p>{t('mobility.mobility.vistaSinMapaBaseMuestra')}</p>
      <MobilityMap point={location} segments={model.segments} target={target} />
    </Suspense>}
    {ready && !selected && <>
      <button className="button herd-primary" disabled={!available || pending || busy || sessions.length >= sessionLimit ||
        sessions.some(entry => entry.state === 'paused' || entry.state === 'interrupted')} onClick={() => change('active')}>{t('mobility.mobility.iniciarRecorrido')}</button>
      {sessions.length >= sessionLimit && <p>{t('mobility.mobility.hay20RecorridosLocalesElimina')}</p>}
      {sessions.length > 0 && <ul className="herd-list">
        {sessions.map(entry => <li key={entry.sessionId}><button className="herd-row" disabled={busy} onClick={() => perform(async () => {
          const points = await sessionPoints(entry.sessionId)
          if (!alive.current) return
          setSamples(points)
          setTarget({ coordinates: points.map(point => point.coordinates) })
          setSelected(entry)
        })}><span><strong>{date.format(entry.startedAt)}{' '}{t('mobility.mobility.lima2')}</strong><span>{t(labels[entry.state])}</span></span></button></li>)}
      </ul>}
    </>}
    {!mocksEnabled && !selected && <RemoteObserved localIds={sessions.map(entry => entry.sessionId)} />}
    {selected && <>
      <h3 tabIndex={-1} ref={title}>{t('mobility.mobility.recorridoDelDispositivo')}</h3>
      <p role="status">{t(labels[selected.state])}{selected.state === 'interrupted' ? t('mobility.mobility.puedenFaltarPosiciones') : ''}</p>
      <p>{t(plural.select(samples.length) === 'one' ? 'mobility.pointsOne' : 'mobility.pointsOther', { count: whole.format(samples.length) })}
        {' · '}{t(plural.select(model.segments.length) === 'one' ? 'mobility.segmentsOne' : 'mobility.segmentsOther', { count: whole.format(model.segments.length) })}
        {' · '}{t('mobility.distance', { distance: whole.format(model.metres), unit: 'm' })}</p>
      {reviewing && <p>{t('mobility.mobility.duracion')}{' '}{minutes((selected.finishedAt ?? selected.changedAt) - selected.startedAt)}{' '}{t('mobility.mobility.minEntrePosicionesDelMismo')}{' '}{minutes(model.observedMs)}{' '}{t('mobility.mobility.minPausasRegistradas')}{' '}{minutes(selected.pausedMs)}{' '}{t('mobility.mobility.min')}</p>}
      <div className="herd-form-actions">
        {active && <button className="button" disabled={busy} onClick={() => change('paused')}>{t('mobility.mobility.pausar')}</button>}
        {!active && !reviewing && samples.length < pointLimit &&
          <button className="button herd-primary" disabled={!available || busy || pending} onClick={() => change('active')}>{t('mobility.mobility.reanudar')}</button>}
        {!reviewing && <button className="button" disabled={busy} onClick={() => change('finished')}>{t('mobility.mobility.finalizarYRevisar')}</button>}
        {samples.length > 0 && <button className="button" onClick={() => setTarget({ coordinates: samples.map(point => point.coordinates) })}>{t('mobility.mobility.verRecorridoCompleto')}</button>}
        {selected.state === 'finished' && <button className="button herd-primary" disabled={busy} onClick={() => change('saved')}>{t('mobility.mobility.guardarRecorridoLocal')}</button>}
        {!active && <button className="button" disabled={busy} onClick={() => {
          setSelected(undefined); setSamples([]); setRemove(false)
        }}>{t('mobility.mobility.volverARecorridosLocales')}</button>}
        {!active && !remove && <button className="button" disabled={busy} onClick={() => setRemove(true)}>{t('mobility.mobility.eliminarRecorrido')}</button>}
      </div>
      {!mocksEnabled && selected.state === 'saved' && samples.length > 0 &&
        <ObservedSync key={selected.sessionId} id={selected.sessionId} />}
      {remove && !active && <div className="herd-form-actions">
        <p>{t('mobility.mobility.seBorraranLosPuntosDe')}</p>
        <button className="button" disabled={busy} onClick={() => setRemove(false)}>{t('mobility.mobility.conservarRecorrido')}</button>
        <button className="button" disabled={busy} onClick={() => perform(async () => {
          await removeLocalObserved(selected.sessionId)
          if (!alive.current) return
          setSessions(entries => entries.filter(entry => entry.sessionId !== selected.sessionId))
          setSelected(undefined); setSamples([]); setRemove(false)
          setNotice({ key: 'mobility.notice.removed' })
        })}>{t('mobility.mobility.confirmarEliminacion')}</button>
      </div>}
    </>}
  </section>
}
