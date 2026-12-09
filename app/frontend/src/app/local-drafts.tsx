import { errorText, message } from '../i18n/runtime'
import { useLocale } from '../i18n/LocaleProvider'
import { useEffect, useState, type ReactNode } from 'react'
import { Link } from 'react-router'
import { LocalDatabaseBlocked, localTransaction } from './local-db'

type LocalDraft<T> = {
  slot: string
  id: string
  modified: string
  schema: 1
  state: 'draft'
  value: T
}

function draftStore<T>(mode: IDBTransactionMode, operation: (store: IDBObjectStore) => IDBRequest<T>) {
  return localTransaction('drafts', mode, operation)
}

export function LocalDraftControls<T>({ slot, value, restore }: { slot: string; value: T; restore: (value: T) => void }) {
  const { t } = useLocale()
  const [draft, setDraft] = useState<LocalDraft<T>>()
  const [notice, setNotice] = useState<Error>()
  const [busy, setBusy] = useState(false)
  const [loaded, setLoaded] = useState(false)
  useEffect(() => {
    let active = true
    void draftStore<LocalDraft<T> | undefined>('readonly', (store) => store.get(slot)).then(
      (saved) => { if (active) { setDraft(saved); setLoaded(true) } },
      (error: unknown) => { if (active) setNotice(error instanceof LocalDatabaseBlocked ? error : message('offline.copy.unavailable')) },
    )
    return () => { active = false }
  }, [slot])

  async function change(remove: boolean) {
    setBusy(true)
    try {
      if (remove) {
        await draftStore('readwrite', (store) => store.delete(slot))
        setDraft(undefined)
        setNotice(message('offline.copy.deleted'))
      } else {
        const saved: LocalDraft<T> = { slot, id: draft?.id ?? crypto.randomUUID(), schema: 1, state: 'draft', modified: new Date().toISOString(), value }
        await draftStore('readwrite', (store) => store.put(saved))
        setDraft(saved)
        setNotice(message('offline.copy.draftSaved'))
      }
    } catch (error) {
      setNotice(error instanceof DOMException && error.name === 'QuotaExceededError'
        ? message('offline.copy.quota')
        : message('offline.copy.changeFailure'))
    } finally {
      setBusy(false)
    }
  }

  return <details className="local-storage">
    <summary>{t('app.local-drafts.borradorLocal')}</summary>
    <p>{t('app.local-drafts.laCopiaQuedaEnEste')}</p>
    {draft && <p>{t('app.local-drafts.guardadoEl')}{' '}{new Date(draft.modified).toLocaleString('es-PE')}.</p>}
    <div className="local-storage-actions">
      <button type="button" className="button" disabled={busy || !loaded} onClick={() => void change(false)}>{draft ? t('app.local-drafts.reemplazarCopiaLocal') : t('app.local-drafts.guardarEnEsteDispositivo')}</button>
      {draft && <>
        <button type="button" className="button" disabled={busy} onClick={() => {
          restore(draft.value)
          setNotice(message('offline.copy.restored'))
        }}>{t('app.local-drafts.recuperarBorrador')}</button>
        <button type="button" className="button" disabled={busy} onClick={() => void change(true)}>{t('app.local-drafts.eliminarCopiaLocal')}</button>
      </>}
    </div>
    <p role="status">{notice && errorText(notice, t)}</p>
  </details>
}

export function LocalCopy<T>({ slot, value, children }: {
  slot: string; value?: T; children: (copy: T) => ReactNode
}) {
  const { t } = useLocale()
  const [saved, setSaved] = useState<{ value: T; date: string }>()
  const [notice, setNotice] = useState<Error>()
  const [busy, setBusy] = useState(false)
  const [loaded, setLoaded] = useState(false)
  useEffect(() => {
    let active = true
    void draftStore<typeof saved>('readonly', (store) => store.get(slot)).then(
      (copy) => { if (active) { setSaved(copy); setLoaded(true) } },
      () => { if (active) setNotice(message('offline.copy.unavailable')) },
    )
    return () => { active = false }
  }, [slot])

  async function change(remove: boolean) {
    setBusy(true)
    try {
      if (remove) {
        await draftStore('readwrite', (store) => store.delete(slot))
        setSaved(undefined)
        setNotice(message('offline.copy.deleted'))
      } else if (value !== undefined) {
        const bytes = new TextEncoder().encode(JSON.stringify(value)).length
        if (bytes > 512 * 1024) {
          setNotice(message('offline.copy.tooLarge'))
          return
        }
        const copy = { slot, value, date: new Date().toISOString(), schema: 1 }
        await draftStore('readwrite', (store) => store.put(copy))
        setSaved(copy)
        setNotice(message('offline.copy.saved'))
      }
    } catch (error) {
      setNotice(error instanceof DOMException && error.name === 'QuotaExceededError'
        ? message('offline.copy.quota')
        : message('offline.copy.changeFailure'))
    } finally {
      setBusy(false)
    }
  }

  return <details className="local-storage">
    <summary>{t('app.local-drafts.copiaEnEsteDispositivo')}</summary>
    <p>{t('app.local-drafts.quienUseEstePerfilDel')}</p>
    {loaded && !saved && <p>{t('app.local-drafts.informacionSinCopiaLocal')}</p>}
    <div className="local-storage-actions">
      {value !== undefined && <button type="button" className="button" disabled={busy || !loaded} onClick={() => void change(false)}>
        {saved ? t('app.local-drafts.actualizarCopiaLocal') : t('app.local-drafts.guardarCopiaLocal')}
      </button>}
      {saved && <button type="button" className="button" disabled={busy} onClick={() => void change(true)}>{t('app.local-drafts.eliminarCopiaLocal')}</button>}
    </div>
    <p role="status">{notice && errorText(notice, t)}</p>
    {saved && <details><summary>{t('app.local-drafts.consultarCopiaLocal')}</summary>
      <p>{t('app.local-drafts.descargadaEl')}{' '}{new Date(saved.date).toLocaleString('es-PE')}.</p>
      {children(saved.value)}
    </details>}
  </details>
}

export function LocalStorageSettings() {
  const { t } = useLocale()
  const [entries, setEntries] = useState<{ slot: string; date: string; route: string; label: Error }[]>([])
  const [notice, setNotice] = useState<Error>()
  const [ready, setReady] = useState(false)
  const [usage, setUsage] = useState<number>()
  async function read() {
    try {
      const records = await draftStore<{ slot: string; modified?: string; date?: string }[]>('readonly', (store) => store.getAll())
      setEntries(records.map(({ slot, modified, date }) => {
        const [kind, group, id] = slot.split(':')
        const [route, label] = kind === 'plan' ? [`/planificador/${group}`, message('offline.copy.plan')]
          : kind === 'weather' ? [group === 'grid' ? '/mapa' : '/', group === 'grid' ? message('offline.copy.grid') : message('offline.copy.point')]
          : kind === 'herd' ? ['/rebano/nuevo', message('offline.copy.herd')]
          : kind === 'territory' ? [`/rebano/${group === 'pastures' ? 'pasturas' : 'recorridos'}${id === 'new' ? '' : '?registro=' + id}`, message('offline.copy.territory')]
          : ['/planificador', message('offline.copy.planning')]
        return { slot, date: date ?? modified ?? '', route, label }
      }))
      setReady(true)
      const estimate = await navigator.storage?.estimate().catch(() => undefined)
      setUsage(estimate?.usage)
    } catch {
      setNotice(message('offline.copy.unavailable'))
    }
  }
  async function remove(slot: string) {
    try {
      await draftStore('readwrite', (store) => store.delete(slot))
      setEntries((items) => items.filter((entry) => entry.slot !== slot))
      setNotice(message('offline.copy.deleted'))
    } catch {
      setNotice(message('offline.copy.deleteFailure'))
    }
  }

  return <div>
    <button type="button" className="button mt-5" onClick={() => void read()}>{t('app.local-drafts.verDatosEnEsteDispositivo')}</button>
    {usage !== undefined && <p>{t('app.local-drafts.usoAproximadoDeEsteSitio')}{' '}{Math.ceil(usage / 1024).toLocaleString('es-PE')}{' '}{t('app.local-drafts.kib')}</p>}
    {ready && entries.length === 0 && <p>{t('app.local-drafts.elDispositivoNoTieneCopias')}</p>}
    {entries.length > 0 && <ul>{entries.map(({ slot, date, route, label }) => <li key={slot}>
      <Link to={route}>{errorText(label, t)} · {new Date(date).toLocaleString('es-PE')}</Link>
      {' '}<button type="button" className="button" aria-label={t('offline.removeCopy', { label: errorText(label, t) })} onClick={() => void remove(slot)}>{t('app.local-drafts.eliminar')}</button>
    </li>)}</ul>}
    <p role="status">{notice && errorText(notice, t)}</p>
  </div>
}
