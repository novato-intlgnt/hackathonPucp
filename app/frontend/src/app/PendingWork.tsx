import { errorText } from '../i18n/runtime'
import { limaFormatter, pendingCount, type Message } from '../i18n/runtime'
import { useLocale } from '../i18n/LocaleProvider'
import { useEffect, useRef, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router'
import { domainUrl, request } from '../api/http'
import type { Herd } from '../features/herds/domain'
import { decode, dependencyProblem, type Operation } from './outbox-contract'
import { cancelOperation, listOperations, OutboxError, retryOperation } from './outbox'

const types = { herd: 'sync.kind.herd', count: 'sync.kind.count', observation: 'sync.kind.observation',
  pasture: 'sync.kind.pasture', plan: 'sync.kind.plan' } as const
const states = {
  pending: 'sync.state.pending', sending: 'sync.state.uncertain', uncertain: 'sync.state.uncertain',
  confirmed: 'sync.state.confirmed', blocked: 'sync.state.blocked', conflict: 'sync.state.conflict',
  failed: 'sync.state.failed', cancelled: 'sync.state.cancelled',
} as const
const reasons = {
  revision_conflict: 'sync.reason.revisionConflict',
  id_conflict: 'sync.reason.idConflict',
  archived_record: 'sync.reason.archived',
  observation_out_of_order: 'sync.reason.observationOrder',
  territory_link_conflict: 'sync.reason.territoryConflict',
  invalid_input: 'sync.reason.invalidInput',
  not_found: 'sync.reason.notFound',
} as const satisfies Record<string, Message>
const date = limaFormatter({ dateStyle: 'medium', timeStyle: 'short',})

export function PendingWork() {
  const { t } = useLocale()
  const client = useQueryClient()
  const [items, setItems] = useState<Operation[]>()
  const [message, setMessage] = useState<'sync.reviewed' | 'sync.cancelled' | 'sync.confirmed'>()
  const [error, setError] = useState<{ key: 'sync.storageError' | 'sync.reviewError' | 'sync.sendError' | 'sync.refreshError' } | { detail: Error }>()
  const [busy, setBusy] = useState<string>()
  const [review, setReview] = useState<{ id: string; herd: Herd }>()
  const running = useRef(false)

  async function load() {
    setItems((await listOperations()).sort((a, b) => b.created - a.created))
  }
  useEffect(() => {
    const refresh = () => void load().catch(() => setError({ key: 'sync.storageError' }))
    refresh()
    window.addEventListener('focus', refresh)
    return () => window.removeEventListener('focus', refresh)
  }, [])

  async function act(op: Operation, action: 'send' | 'cancel' | 'review') {
    if (running.current) return
    running.current = true
    setBusy(op.id)
    setMessage(undefined)
    setError(undefined)
    try {
      if (action === 'review') {
        const herd = await request<Herd>('/v1/herds/' + op.target, { urlFor: domainUrl })
        setReview({ id: op.id, herd })
        setMessage('sync.reviewed')
      } else if (action === 'cancel') {
        await cancelOperation(op.id)
        setMessage('sync.cancelled')
      } else {
        await retryOperation(op.id)
        await Promise.all(['domain', 'planning'].map((key) => client.invalidateQueries({ queryKey: [key] })))
        setMessage('sync.confirmed')
      }
    } catch (failure) {
      setError(failure instanceof OutboxError ? { detail: failure }
        : { key: action === 'review' ? 'sync.reviewError' : 'sync.sendError' })
    } finally {
      try { await load() } catch { setError({ key: 'sync.refreshError' }) }
      running.current = false
      setBusy(undefined)
    }
  }

  return <section id="trabajo-pendiente" className="surface mt-6 p-6" aria-labelledby="pending-heading">
    <h2 id="pending-heading">{t('sync.pendingHeading')}</h2>
    <p>{t('app.pendingWork.lasOperacionesQuedanEnEste')}</p>
    {items && <p>{pendingCount(t, items.filter((item) => !['confirmed', 'cancelled'].includes(item.state)).length)}</p>}
    <p role="status">{message && t(message)}</p>
    {error && <p role="alert">{'key' in error ? t(error.key) : errorText(error.detail, t)}</p>}
    <button type="button" className="button" onClick={() => {
      setError(undefined)
      void load().catch(() => setError({ key: 'sync.storageError' }))
    }}>{t('app.pendingWork.actualizarLista')}</button>
    <ul className="pending-list">{items?.map((item) => {
      let body
      try { body = decode(item).body } catch { return <li key={item.id}>{t('app.pendingWork.operacionLocalIlegibleSeConserva')}</li> }
      const retry = ['pending', 'sending', 'uncertain', 'blocked'].includes(item.state)
      const uncertain = ['sending', 'uncertain'].includes(item.state)
      const reason = item.dependencies.length && retry ? dependencyProblem(item, items) : undefined
      const failure = item.failure?.code
      const current = review?.id === item.id ? review.herd : undefined
      return <li key={item.id}>
        <strong>{t(types[item.kind])}</strong> · <time dateTime={new Date(item.created).toISOString()}>{date.format(item.created)}</time>
        <p>{t(busy === item.id && retry ? 'app.pendingWork.procesandoSolicitud' : reason ? states.blocked : states[item.state])}</p>
        {uncertain && <p>{t('app.pendingWork.elServicioPodriaHaberGuardado')}</p>}
        {failure && Object.hasOwn(reasons, failure) && <p>{t(reasons[failure as keyof typeof reasons])}</p>}
        {reason && <p>{errorText(reason, t)}</p>}
        {item.retryAt && item.retryAt > Date.now() && <p>{t('app.pendingWork.proximoIntentoDesdeLas')}{' '}{date.format(item.retryAt)}.</p>}
        {item.state === 'confirmed' && item.kind === 'plan' && <Link to={'/planificador/' + item.identity}>{t('app.pendingWork.abrirPlanConfirmado')}</Link>}
        {item.state === 'confirmed' && item.kind === 'herd' && <Link to={'/rebano/' + item.identity}>{t('app.pendingWork.abrirRebanoConfirmado')}</Link>}
        {item.state === 'conflict' && item.kind === 'plan' && <Link to="/planificador" state={{ reviewPlan: body }}>{t('app.pendingWork.revisarReferenciasEnElPlanificador')}</Link>}
        <div className="local-storage-actions">
          {retry && <button className="button" disabled={!!busy || !!reason} onClick={() => void act(item, 'send')}>{uncertain ? t('app.pendingWork.conciliarEnvio') : t('app.pendingWork.enviarRegistro')}</button>}
          {retry && !item.attempts && <button className="button" disabled={!!busy} onClick={() => void act(item, 'cancel')}>{t('app.pendingWork.cancelarEnvio')}</button>}
          {item.state === 'conflict' && item.target && <button className="button" disabled={!!busy} onClick={() => void act(item, 'review')}>{t('app.pendingWork.consultarRebanoVigente')}</button>}
        </div>
        {current && <>
          <p>{current.name} · {current.archived_at ? t('app.pendingWork.archivado') : t('app.pendingWork.activo')}</p>
          {item.kind === 'count' && <p>{t('app.pendingWork.totalEnviado')}{' '}{body.head_count}{t('app.pendingWork.totalVigente')}{' '}{current.head_count ?? t('app.pendingWork.desconocido')}.</p>}
          <p>{t('app.pendingWork.fechaObservada')}{' '}{date.format(new Date(body.observed_at))}{' '}{t('app.pendingWork.lima')}</p>
          {!current.archived_at && <Link to={'/rebano/' + current.id} state={{ reviewRecord: { kind: item.kind, body } }}>{t('app.pendingWork.revisarDatosEnElFormulario')}</Link>}
        </>}
      </li>
    })}</ul>
  </section>
}
