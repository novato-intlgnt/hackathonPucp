import { useLocale } from '../../i18n/LocaleProvider'
﻿import { useEffect, useRef, useState } from 'react'
import { domainUrl, request } from '../../api/http'
import { LinkChoice } from '../herds/RealTerritory'
import { cancelObserved, observedOperation, prepareObserved, sendObserved } from './observed-outbox'
import type { ObservedConsent } from './observed-serializer'

type Choice = 'herd' | 'zone'
type Selection = NonNullable<ObservedConsent['herd']> & { name: string }

export default function ObservedSync({ id }: { id: string }) {
  const { t } = useLocale()
  const [op, setOp] = useState<Awaited<ReturnType<typeof observedOperation>>>()
  const [loaded, setLoaded] = useState(false)
  const [editing, setEditing] = useState(false)
  const [consent, setConsent] = useState(false)
  const [references, setReferences] = useState<Partial<Record<Choice, Selection>>>({})
  const [progress, setProgress] = useState('')
  const [error, setError] = useState('')
  const controller = useRef<AbortController>(null)
  useEffect(() => {
    let alive = true
    void observedOperation(id).then(value => {
      if (alive) { setOp(value); setLoaded(true) }
    }).catch(() => { if (alive) setError('No se pudo consultar el estado del envío local.') })
    return () => { alive = false; controller.current?.abort() }
  }, [id])

  async function run(action: (signal: AbortSignal) => Promise<void>, label: string) {
    if (controller.current) return
    const current = new AbortController()
    controller.current = current
    setError('')
    setProgress(label)
    try { await action(current.signal) }
    catch (failure) { setError(failure instanceof Error ? failure.message : 'No se completó la operación.') }
    finally {
      try { setOp(await observedOperation(id)) }
      catch { setError('No se pudo actualizar el estado local.') }
      controller.current = null
      setProgress('')
    }
  }

  function choose(kind: Choice, key: string) {
    void run(async signal => {
      const reference = key ? await request<{ id: string; name: string; version: string; archived_at: string | null }>(
        '/v1/' + (kind === 'herd' ? 'herds/' : 'zones/') + key, { urlFor: domainUrl, signal }) : undefined
      if (reference && (reference.id !== key || reference.archived_at)) throw new Error('Selecciona un registro activo.')
      setReferences(current => ({ ...current, [kind]: reference && { id: reference.id, name: reference.name, version: String(reference.version) } }))
    }, 'Consultando la revisión…')
  }

  const retryable = op && ['pending', 'sending', 'uncertain'].includes(op.state)
  const revisable = !op || (['failed', 'conflict'].includes(op.state) && !['observed_deleted', 'id_conflict'].includes(op.failure?.code ?? ''))
  return <section aria-label={t('mobility.observedSync.sincronizacionDelRecorridoObservado')}>
    <h4>{t('mobility.observedSync.sincronizacionConElServidor')}</h4>
    {error && <p role="alert">{error}</p>}
    <p role="status">{progress || (op && {
      pending: 'Preparado para enviar.', sending: 'Falta confirmar el último envío.', uncertain: 'Respuesta incierta.',
      confirmed: 'Confirmado por el servidor.', failed: 'Envío rechazado.', conflict: 'Conflicto al sincronizar.',
    }[op.state])}</p>
    {op?.failure?.code && <p>{op.failure.code}</p>}
    {op?.receipt && <p>{t('mobility.observedSync.recibo')}{' '}{op.receipt.id} · <time dateTime={op.receipt.confirmed_at}>{op.receipt.confirmed_at}</time></p>}
    {op && !editing && (['herd', 'zone'] as const).map(kind => {
      const ref = op.selection[kind]
      return ref && <p key={kind}>{kind === 'herd' ? t('mobility.observedSync.rebano') : t('mobility.observedSync.pastura')} {ref.id}{' '}{t('mobility.observedSync.revision')}{' '}{ref.version}</p>
    })}
    {loaded && revisable && !editing && <button className="button" disabled={!!progress} onClick={() => {
      setConsent(false); setReferences({}); setEditing(true)
    }}>{t('mobility.observedSync.prepararSincronizacion')}</button>}
    {editing && <fieldset disabled={!!progress}>
      <legend>{t('mobility.observedSync.referenciasYConsentimiento')}</legend>
      <LinkChoice collection="herds" value={references.herd?.id ?? ''} onChange={value => choose('herd', value)} />
      {references.herd && <p>{references.herd.name}{' '}{t('mobility.observedSync.revision')}{' '}{references.herd.version}</p>}
      <LinkChoice collection="zones" value={references.zone?.id ?? ''} onChange={value => choose('zone', value)} />
      {references.zone && <p>{references.zone.name}{' '}{t('mobility.observedSync.revision')}{' '}{references.zone.version}</p>}
      <label><input type="checkbox" checked={consent} onChange={event => setConsent(event.target.checked)} />{t('mobility.observedSync.autorizoElEnvioDeLas')}{' '}</label>
      <button className="button" disabled={!consent} onClick={() => void run(async () => {
        await prepareObserved(id, { consent: true, ...references })
        setEditing(false)
      }, 'Preparando el envío…')}>{t('mobility.observedSync.guardarIntencionDeEnvio')}</button>
      <button className="button" onClick={() => setEditing(false)}>{t('mobility.observedSync.volver')}</button>
    </fieldset>}
    {retryable && <button className="button" disabled={!!progress} onClick={() => void run(
      signal => sendObserved(id, signal, setProgress), 'Comprobando la intención…',
    )}>{op.state === 'pending' ? t('mobility.observedSync.enviarAlServidor') : t('mobility.observedSync.reintentarYRecuperarRecibo')}</button>}
    {op?.state === 'pending' && !progress && <button className="button" onClick={() => void run(
      () => cancelObserved(id), 'Cancelando la preparación…',
    )}>{t('mobility.observedSync.cancelarPreparacion')}</button>}
    {progress && retryable && <button className="button" onClick={() => controller.current?.abort()}>{t('mobility.observedSync.cancelarEsperaLocal')}</button>}
  </section>
}
