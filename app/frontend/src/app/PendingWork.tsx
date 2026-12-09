import { limaFormatter, pendingCount } from '../i18n/runtime'
import { useLocale } from '../i18n/LocaleProvider'
﻿import { useEffect, useRef, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router'
import { domainUrl, request } from '../api/http'
import type { Herd } from '../features/herds/domain'
import { decode, dependencyProblem, type Operation } from './outbox-contract'
import { cancelOperation, listOperations, OutboxError, retryOperation } from './outbox'

const types = { herd: 'Alta de rebaño', count: 'Conteo', observation: 'Observación', pasture: 'Alta de pastura', plan: 'Guardado de plan' }
const states = {
  pending: 'Pendiente de envío', sending: 'Resultado por confirmar', uncertain: 'Resultado por confirmar',
  confirmed: 'Confirmada por el servicio', blocked: 'Bloqueada', conflict: 'Requiere revisión',
  failed: 'Rechazada por el servicio', cancelled: 'Envío cancelado',
}
const reasons: Record<string, string> = {
  revision_conflict: 'El registro cambió desde que preparaste la operación.',
  id_conflict: 'El servicio conserva otra operación con la misma identidad.',
  archived_record: 'Un registro requerido está archivado.',
  observation_out_of_order: 'La fecha observada es anterior al último conteo.',
  territory_link_conflict: 'Cambió un vínculo territorial requerido.',
  invalid_input: 'Revisa los datos ingresados.',
  not_found: 'El servicio no encontró una referencia requerida.',
}
const date = limaFormatter({ dateStyle: 'medium', timeStyle: 'short',})

export function PendingWork() {
  const { t } = useLocale()
  const client = useQueryClient()
  const [items, setItems] = useState<Operation[]>()
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState<string>()
  const [review, setReview] = useState<{ id: string; herd: Herd }>()
  const running = useRef(false)

  async function load() {
    setItems((await listOperations()).sort((a, b) => b.created - a.created))
  }
  useEffect(() => {
    const refresh = () => void load().catch(() => setError('No se pudo consultar el almacenamiento local.'))
    refresh()
    window.addEventListener('focus', refresh)
    return () => window.removeEventListener('focus', refresh)
  }, [])

  async function act(op: Operation, action: 'send' | 'cancel' | 'review') {
    if (running.current) return
    running.current = true
    setBusy(op.id)
    setMessage('')
    setError('')
    try {
      if (action === 'review') {
        const herd = await request<Herd>('/v1/herds/' + op.target, { urlFor: domainUrl })
        setReview({ id: op.id, herd })
        setMessage('Registro vigente consultado.')
      } else if (action === 'cancel') {
        await cancelOperation(op.id)
        setMessage('Envío pendiente cancelado.')
      } else {
        await retryOperation(op.id)
        await Promise.all(['domain', 'planning'].map((key) => client.invalidateQueries({ queryKey: [key] })))
        setMessage('El servicio confirmó el registro.')
      }
    } catch (failure) {
      setError(failure instanceof OutboxError ? failure.message
        : action === 'review' ? 'No se pudo consultar el registro vigente.'
        : 'El envío no se confirmó. Consulta el estado del registro.')
    } finally {
      try { await load() } catch { setError('No se pudo actualizar el estado local. Vuelve a consultar antes de repetir el envío.') }
      running.current = false
      setBusy(undefined)
    }
  }

  return <section id="trabajo-pendiente" className="surface mt-6 p-6" aria-labelledby="pending-heading">
    <h2 id="pending-heading">{t('sync.pendingHeading')}</h2>
    <p>Las operaciones quedan en este perfil del navegador. Envía o concilia cada registro cuando tengas conexión.</p>
    {items && <p>{pendingCount(t, items.filter((item) => !['confirmed', 'cancelled'].includes(item.state)).length)}</p>}
    <p role="status">{message}</p>
    {error && <p role="alert">{error}</p>}
    <button type="button" className="button" onClick={() => {
      setError('')
      void load().catch(() => setError('No se pudo consultar el almacenamiento local.'))
    }}>Actualizar lista</button>
    <ul className="pending-list">{items?.map((item) => {
      let body
      try { body = decode(item).body } catch { return <li key={item.id}>Operación local ilegible. Se conserva en este perfil.</li> }
      const retry = ['pending', 'sending', 'uncertain', 'blocked'].includes(item.state)
      const uncertain = ['sending', 'uncertain'].includes(item.state)
      const reason = item.dependencies.length && retry ? dependencyProblem(item, items) : undefined
      const current = review?.id === item.id ? review.herd : undefined
      return <li key={item.id}>
        <strong>{types[item.kind]}</strong> · <time dateTime={new Date(item.created).toISOString()}>{date.format(item.created)}</time>
        <p>{busy === item.id && retry ? 'Procesando solicitud…' : reason ? states.blocked : states[item.state]}</p>
        {uncertain && <p>El servicio podría haber guardado el registro. Repite el envío para recuperar su confirmación.</p>}
        {item.failure?.code && reasons[item.failure.code] && <p>{reasons[item.failure.code]}</p>}
        {reason && <p>{reason}</p>}
        {item.retryAt && item.retryAt > Date.now() && <p>Próximo intento desde las {date.format(item.retryAt)}.</p>}
        {item.state === 'confirmed' && item.kind === 'plan' && <Link to={'/planificador/' + item.identity}>Abrir plan confirmado</Link>}
        {item.state === 'confirmed' && item.kind === 'herd' && <Link to={'/rebano/' + item.identity}>Abrir rebaño confirmado</Link>}
        {item.state === 'conflict' && item.kind === 'plan' && <Link to="/planificador" state={{ reviewPlan: body }}>Revisar referencias en el planificador</Link>}
        <div className="local-storage-actions">
          {retry && <button className="button" disabled={!!busy || !!reason} onClick={() => void act(item, 'send')}>{uncertain ? 'Conciliar envío' : 'Enviar registro'}</button>}
          {retry && !item.attempts && <button className="button" disabled={!!busy} onClick={() => void act(item, 'cancel')}>Cancelar envío</button>}
          {item.state === 'conflict' && item.target && <button className="button" disabled={!!busy} onClick={() => void act(item, 'review')}>Consultar rebaño vigente</button>}
        </div>
        {current && <>
          <p>{current.name} · {current.archived_at ? 'Archivado' : 'Activo'}</p>
          {item.kind === 'count' && <p>Total enviado: {body.head_count}. Total vigente: {current.head_count ?? 'desconocido'}.</p>}
          <p>Fecha observada: {date.format(new Date(body.observed_at))} (Lima).</p>
          {!current.archived_at && <Link to={'/rebano/' + current.id} state={{ reviewRecord: { kind: item.kind, body } }}>Revisar datos en el formulario</Link>}
        </>}
      </li>
    })}</ul>
  </section>
}
