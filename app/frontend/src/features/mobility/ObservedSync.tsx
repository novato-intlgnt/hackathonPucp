import { errorText, message } from '../../i18n/runtime'
import { useLocale } from '../../i18n/LocaleProvider'
﻿import { useEffect, useRef, useState } from 'react'
import { domainUrl, request } from '../../api/http'
import { LinkChoice } from '../herds/RealTerritory'
import { type UploadProgress, cancelObserved, observedOperation, prepareObserved, sendObserved } from './observed-outbox'
import type { ObservedConsent } from './observed-serializer'

type Progress = UploadProgress |
  'mobility.observedSync.reference' | 'mobility.observedSync.prepare' |
  'mobility.observedSync.verifyIntent' | 'mobility.observedSync.cancel'

type Choice = 'herd' | 'zone'
type Selection = NonNullable<ObservedConsent['herd']> & { name: string }

export default function ObservedSync({ id }: { id: string }) {
  const { t } = useLocale()
  const [op, setOp] = useState<Awaited<ReturnType<typeof observedOperation>>>()
  const [loaded, setLoaded] = useState(false)
  const [editing, setEditing] = useState(false)
  const [consent, setConsent] = useState(false)
  const [references, setReferences] = useState<Partial<Record<Choice, Selection>>>({})
  const [progress, setProgress] = useState<Progress>()
  const [error, setError] = useState<Error>()
  const controller = useRef<AbortController>(null)
  useEffect(() => {
    let alive = true
    void observedOperation(id).then(value => {
      if (alive) { setOp(value); setLoaded(true) }
    }).catch(() => { if (alive) setError(message('mobility.observedSync.loadError')) })
    return () => { alive = false; controller.current?.abort() }
  }, [id])

  async function run(action: (signal: AbortSignal) => Promise<void>, label: Progress) {
    if (controller.current) return
    const current = new AbortController()
    controller.current = current
    setError(undefined)
    setProgress(label)
    try { await action(current.signal) }
    catch (failure) { setError(failure instanceof Error ? failure : message('mobility.observedSync.operationError')) }
    finally {
      try { setOp(await observedOperation(id)) }
      catch { setError(message('mobility.observedSync.refreshError')) }
      controller.current = null
      setProgress(undefined)
    }
  }

  function choose(kind: Choice, key: string) {
    void run(async signal => {
      const reference = key ? await request<{ id: string; name: string; version: string; archived_at: string | null }>(
        '/v1/' + (kind === 'herd' ? 'herds/' : 'zones/') + key, { urlFor: domainUrl, signal }) : undefined
      if (reference && (reference.id !== key || reference.archived_at)) throw message('mobility.observedSync.activeRecord')
      setReferences(current => ({ ...current, [kind]: reference && { id: reference.id, name: reference.name, version: String(reference.version) } }))
    }, 'mobility.observedSync.reference')
  }

  const retryable = op && ['pending', 'sending', 'uncertain'].includes(op.state)
  const revisable = !op || (['failed', 'conflict'].includes(op.state) && !['observed_deleted', 'id_conflict'].includes(op.failure?.code ?? ''))
  return <section aria-label={t('mobility.observedSync.sincronizacionDelRecorridoObservado')}>
    <h4>{t('mobility.observedSync.sincronizacionConElServidor')}</h4>
    {error && <p role="alert">{errorText(error, t)}</p>}
    <p role="status">{progress ? t(progress) : op && t(({
      pending: 'mobility.observedSync.pending', sending: 'mobility.observedSync.sending', uncertain: 'mobility.observedSync.uncertain',
      confirmed: 'mobility.observedSync.confirmed', failed: 'mobility.observedSync.failed', conflict: 'mobility.observedSync.conflict',
    } as const)[op.state])}</p>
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
      }, 'mobility.observedSync.prepare')}>{t('mobility.observedSync.guardarIntencionDeEnvio')}</button>
      <button className="button" onClick={() => setEditing(false)}>{t('mobility.observedSync.volver')}</button>
    </fieldset>}
    {retryable && <button className="button" disabled={!!progress} onClick={() => void run(
      signal => sendObserved(id, signal, setProgress), 'mobility.observedSync.verifyIntent',
    )}>{op.state === 'pending' ? t('mobility.observedSync.enviarAlServidor') : t('mobility.observedSync.reintentarYRecuperarRecibo')}</button>}
    {op?.state === 'pending' && !progress && <button className="button" onClick={() => void run(
      () => cancelObserved(id), 'mobility.observedSync.cancel',
    )}>{t('mobility.observedSync.cancelarPreparacion')}</button>}
    {progress && retryable && <button className="button" onClick={() => controller.current?.abort()}>{t('mobility.observedSync.cancelarEsperaLocal')}</button>}
  </section>
}
