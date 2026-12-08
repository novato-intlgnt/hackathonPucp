import { useEffect, useState, type ReactNode } from 'react'
import { Link } from 'react-router'
import { mocksEnabled } from '../api/http'

type LocalDraft<T> = {
  slot: string
  id: string
  modified: string
  schema: 1
  state: 'draft'
  value: T
}

async function draftStore<T>(mode: IDBTransactionMode, operation: (store: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  const database = await new Promise<IDBDatabase>((resolve, reject) => {
    const request = indexedDB.open(`pastoreo-${mocksEnabled ? 'demo' : 'real'}`, 1)
    request.onupgradeneeded = () => request.result.createObjectStore('drafts', { keyPath: 'slot' })
    request.onerror = () => reject(request.error)
    request.onblocked = () => {
      reject(new Error('Cierra las otras pestañas de Pastoreo Andino e inténtalo de nuevo.'))
      request.onsuccess = () => request.result.close()
    }
    request.onsuccess = () => resolve(request.result)
  })
  database.onversionchange = () => database.close()
  try {
    return await new Promise<T>((resolve, reject) => {
      const transaction = database.transaction('drafts', mode)
      const request = operation(transaction.objectStore('drafts'))
      transaction.oncomplete = () => resolve(request.result)
      transaction.onabort = () => reject(request.error ?? transaction.error)
    })
  } finally {
    database.close()
  }
}

export function LocalDraftControls<T>({ slot, value, restore }: { slot: string; value: T; restore: (value: T) => void }) {
  const [draft, setDraft] = useState<LocalDraft<T>>()
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [loaded, setLoaded] = useState(false)
  useEffect(() => {
    let active = true
    void draftStore<LocalDraft<T> | undefined>('readonly', (store) => store.get(slot)).then(
      (saved) => { if (active) { setDraft(saved); setLoaded(true) } },
      () => { if (active) setMessage('El almacenamiento local no está disponible.') },
    )
    return () => { active = false }
  }, [slot])

  async function change(remove: boolean) {
    setBusy(true)
    try {
      if (remove) {
        await draftStore('readwrite', (store) => store.delete(slot))
        setDraft(undefined)
        setMessage('Copia local eliminada.')
      } else {
        const saved: LocalDraft<T> = { slot, id: draft?.id ?? crypto.randomUUID(), schema: 1, state: 'draft', modified: new Date().toISOString(), value }
        await draftStore('readwrite', (store) => store.put(saved))
        setDraft(saved)
        setMessage('Borrador guardado en este dispositivo.')
      }
    } catch (error) {
      setMessage(error instanceof DOMException && error.name === 'QuotaExceededError'
        ? 'Falta espacio. Elimina una copia local y vuelve a intentar.'
        : 'No se pudo cambiar la copia local. Puedes volver a intentar.')
    } finally {
      setBusy(false)
    }
  }

  return <details className="local-storage">
    <summary>Borrador local</summary>
    <p>La copia queda en este navegador y puede verla quien use el mismo perfil. Puedes eliminarla aquí.</p>
    {draft && <p>Guardado el {new Date(draft.modified).toLocaleString('es-PE')}.</p>}
    <div className="local-storage-actions">
      <button type="button" className="button" disabled={busy || !loaded} onClick={() => void change(false)}>{draft ? 'Reemplazar copia local' : 'Guardar en este dispositivo'}</button>
      {draft && <>
        <button type="button" className="button" disabled={busy} onClick={() => {
          restore(draft.value)
          setMessage('Borrador recuperado.')
        }}>Recuperar borrador</button>
        <button type="button" className="button" disabled={busy} onClick={() => void change(true)}>Eliminar copia local</button>
      </>}
    </div>
    <p role="status">{message}</p>
  </details>
}

export function LocalCopy<T>({ slot, value, children }: {
  slot: string; value?: T; children: (copy: T) => ReactNode
}) {
  const [saved, setSaved] = useState<{ value: T; date: string }>()
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [loaded, setLoaded] = useState(false)
  useEffect(() => {
    let active = true
    void draftStore<typeof saved>('readonly', (store) => store.get(slot)).then(
      (copy) => { if (active) { setSaved(copy); setLoaded(true) } },
      () => { if (active) setMessage('El almacenamiento local no está disponible.') },
    )
    return () => { active = false }
  }, [slot])

  async function change(remove: boolean) {
    setBusy(true)
    try {
      if (remove) {
        await draftStore('readwrite', (store) => store.delete(slot))
        setSaved(undefined)
        setMessage('Copia local eliminada.')
      } else if (value !== undefined) {
        const bytes = new TextEncoder().encode(JSON.stringify(value)).length
        if (bytes > 512 * 1024) {
          setMessage('Esta copia supera el límite de 512 KiB.')
          return
        }
        const copy = { slot, value, date: new Date().toISOString(), schema: 1 }
        await draftStore('readwrite', (store) => store.put(copy))
        setSaved(copy)
        setMessage('Copia guardada en este dispositivo.')
      }
    } catch (error) {
      setMessage(error instanceof DOMException && error.name === 'QuotaExceededError'
        ? 'Falta espacio. Elimina una copia local y vuelve a intentar.'
        : 'No se pudo cambiar la copia local. Puedes volver a intentar.')
    } finally {
      setBusy(false)
    }
  }

  return <details className="local-storage">
    <summary>Copia en este dispositivo</summary>
    <p>Quien use este perfil del navegador puede ver la copia. Puedes eliminarla aquí.</p>
    {loaded && !saved && <p>Información sin copia local.</p>}
    <div className="local-storage-actions">
      {value !== undefined && <button type="button" className="button" disabled={busy || !loaded} onClick={() => void change(false)}>
        {saved ? 'Actualizar copia local' : 'Guardar copia local'}
      </button>}
      {saved && <button type="button" className="button" disabled={busy} onClick={() => void change(true)}>Eliminar copia local</button>}
    </div>
    <p role="status">{message}</p>
    {saved && <details><summary>Consultar copia local</summary>
      <p>Descargada el {new Date(saved.date).toLocaleString('es-PE')}.</p>
      {children(saved.value)}
    </details>}
  </details>
}

export function LocalStorageSettings() {
  const [entries, setEntries] = useState<{ slot: string; date: string; route: string; label: string }[]>([])
  const [message, setMessage] = useState('')
  const [ready, setReady] = useState(false)
  const [usage, setUsage] = useState<number>()
  async function read() {
    try {
      const records = await draftStore<{ slot: string; modified?: string; date?: string }[]>('readonly', (store) => store.getAll())
      setEntries(records.map(({ slot, modified, date }) => {
        const [kind, group, id] = slot.split(':')
        const [route, label] = kind === 'plan' ? [`/planificador/${group}`, 'Plan histórico']
          : kind === 'weather' ? [group === 'grid' ? '/mapa' : '/', group === 'grid' ? 'Grilla histórica' : 'Punto meteorológico histórico']
          : kind === 'herd' ? ['/rebano/nuevo', 'Borrador de rebaño']
          : kind === 'territory' ? [`/rebano/${group === 'pastures' ? 'pasturas' : 'recorridos'}${id === 'new' ? '' : '?registro=' + id}`, 'Borrador territorial']
          : ['/planificador', 'Borrador del planificador']
        return { slot, date: date ?? modified ?? '', route, label }
      }))
      setReady(true)
      const estimate = await navigator.storage?.estimate().catch(() => undefined)
      setUsage(estimate?.usage)
    } catch {
      setMessage('El almacenamiento local no está disponible.')
    }
  }
  async function remove(slot: string) {
    try {
      await draftStore('readwrite', (store) => store.delete(slot))
      setEntries((items) => items.filter((entry) => entry.slot !== slot))
      setMessage('Copia local eliminada.')
    } catch {
      setMessage('No se pudo eliminar la copia local.')
    }
  }

  return <div>
    <button type="button" className="button mt-5" onClick={() => void read()}>Ver datos en este dispositivo</button>
    {usage !== undefined && <p>Uso aproximado de este sitio, incluida la aplicación: {Math.ceil(usage / 1024).toLocaleString('es-PE')} KiB.</p>}
    {ready && entries.length === 0 && <p>El dispositivo no tiene copias guardadas en este perfil.</p>}
    {entries.length > 0 && <ul>{entries.map(({ slot, date, route, label }) => <li key={slot}>
      <Link to={route}>{label} · {new Date(date).toLocaleString('es-PE')}</Link>
      {' '}<button type="button" className="button" aria-label={`Eliminar copia local de ${label}`} onClick={() => void remove(slot)}>Eliminar</button>
    </li>)}</ul>}
    <p role="status">{message}</p>
  </div>
}
