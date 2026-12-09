import { limaFormatter } from '../../i18n/runtime'
import { useState, type FormEvent } from 'react'
import { Link } from 'react-router'
import { useQuery } from '@tanstack/react-query'
import { domainUrl, request } from '../../api/http'
import { herdDetailKey, validateDraft, type Herd } from './domain'
import { changesFor, domainFailure, useDomainWrite } from './domain-write'

type Action = 'name' | 'count' | 'observation' | 'archive'
type RecordItem = {
  id: string; observed_at: string; created_at: string
} & ({ kind: 'count'; head_count: number } | { kind: 'observation'; text: string })
type RecordPage = { records: RecordItem[]; next_cursor: string | null }
const dateFormat = limaFormatter({ dateStyle: 'medium', timeStyle: 'short',})
const labels = { name: 'Editar nombre', count: 'Registrar conteo', observation: 'Añadir observación', archive: 'Archivar rebaño' }

type ReviewRecord = { kind: 'count' | 'observation'; body: { observed_at: string; head_count?: number; text?: string } }

export function HerdManagement({ herd, refresh, reviewRecord }: { herd: Herd; refresh: () => Promise<Herd | undefined>; reviewRecord?: ReviewRecord }) {
  const reviewDraft = herd.archived_at ? undefined : reviewRecord
  const [action, setAction] = useState<Action | undefined>(reviewDraft?.kind)
  const [value, setValue] = useState(String(reviewDraft?.body.head_count ?? reviewDraft?.body.text ?? ''))
  const [observed, setObserved] = useState(() => reviewDraft
    ? new Date(Date.parse(reviewDraft.body.observed_at) - 5 * 3600_000).toISOString().slice(0, 23)
    : '')
  const [version, setVersion] = useState(herd.version)
  const [cursor, setCursor] = useState<string | null>(null)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [reviewing, setReviewing] = useState(false)
  const path = '/v1/herds/' + herd.id
  const history = useQuery({
    queryKey: [...herdDetailKey(herd.id), 'records', cursor],
    queryFn: ({ signal }) => request<RecordPage>(path + '/records', {
      urlFor: domainUrl, signal, query: { limit: 20, ...(cursor ? { after: cursor } : {}) },
    }),
  })
  const save = useDomainWrite(() => {
    setAction(undefined)
    setCursor(null)
    setNotice('Registro guardado.')
  })

  function start(next: Action) {
    setValue(next === 'name' ? herd.name : '')
    setObserved('')
    setVersion(herd.version)
    setAction(next)
    setError('')
    setNotice('')
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const validation = validateDraft({ name: action === 'name' ? value : herd.name, count: action === 'count' ? value : '' })
    const invalid = action === 'name' ? validation.name : action === 'count' ? validation.count || (!value && 'Ingresa el total observado.')
      : action === 'observation' && (!value.trim() || [...value.trim()].length > 1000) && 'Escribe una observación de 1 a 1 000 caracteres.'
    if (invalid) { setError(invalid); return }
    const moment = new Date(observed + '-05:00')
    if ((action === 'count' || action === 'observation') && (!/^\d{4}-/.test(observed) || !Number.isFinite(moment.getTime()))) {
      setError('Ingresa una fecha y hora observadas válidas.')
      return
    }
    setError('')
    save.send(() => {
      if (action === 'name' || action === 'archive') {
        return { path, method: 'PUT', body: changesFor(version, action === 'name' ? { name: value.trim() } : { archived: true }) }
      }
      const observed_at = moment.toISOString()
      const fields = action === 'count' ? { head_count: Number(value), base_version: version } : { text: value.trim() }
      return { path: path + '/records', body: { id: crypto.randomUUID(), kind: action, observed_at, ...fields } }
    })
  }

  async function review() {
    setReviewing(true)
    const current = await refresh()
    setReviewing(false)
    if (!current) { setError('Vuelve a intentar consultar el registro vigente.'); return }
    setVersion(current.version)
    setError('')
    save.review()
    setNotice('Registro actualizado. Revisa tu borrador antes de confirmar.')
  }

  return <>
    {notice && <p role="status" className="herd-notice">{notice}</p>}
    {!herd.archived_at && !action && <div className="herd-form-actions">{(Object.keys(labels) as Action[]).map((key) =>
      <button key={key} className="button" onClick={() => start(key)}>{labels[key]}</button>)}</div>}
    {action && <form className="herd-form" onSubmit={submit}>
      <h3>{labels[action]}</h3>
      {action === 'archive' ? <p>El rebaño quedará archivado. Su detalle, historial y vínculos existentes seguirán disponibles.</p>
        : <label>{action === 'name' ? 'Nombre del rebaño' : action === 'count' ? 'Total de animales observados' : 'Observación'}
          {action === 'observation' ? <textarea required value={value} readOnly={save.locked} onChange={(e) => setValue(e.target.value)} />
            : <input required value={value} readOnly={save.locked} inputMode={action === 'count' ? 'numeric' : undefined}
              aria-describedby={error ? 'herd-manage-error' : undefined} onChange={(e) => setValue(e.target.value)} />}
        </label>}
      {(action === 'count' || action === 'observation') && <label>Fecha y hora observadas (Lima)
        <input required type="datetime-local" value={observed} readOnly={save.locked} onChange={(e) => setObserved(e.target.value)} />
      </label>}
      {error && <p role="alert" id="herd-manage-error">{error}</p>}
      {save.error && <p role="alert">{domainFailure(save.error)} <Link to="/ajustes#trabajo-pendiente">Trabajo pendiente</Link></p>}
      {herd.archived_at && <p role="status">Este rebaño ya está archivado.</p>}
      <div className="herd-form-actions">
        <button type="button" className="button" disabled={save.isPending || reviewing}
          onClick={() => { save.review(); setAction(undefined) }}>Cancelar</button>
        {save.rejected && <button type="button" className="button" disabled={reviewing} onClick={() => void review()}>Consultar registro y revisar borrador</button>}
        {!save.rejected && <button className="button herd-primary" disabled={(!!herd.archived_at && !save.locked) || save.isPending || reviewing}>
          {save.isPending ? 'Guardando…' : save.isError ? 'Repetir solicitud' : action === 'archive' ? 'Confirmar archivo' : 'Guardar'}
        </button>}
      </div>
    </form>}
    <section className="herd-history" aria-labelledby="herd-history">
      <h3 id="herd-history">Historial de manejo</h3>
      {history.isPending && <p role="status">Cargando historial…</p>}
      {history.isError && <><p role="alert">{domainFailure(history.error)}</p><button className="button" onClick={() => void history.refetch()}>Volver a intentar</button></>}
      {history.data?.records.length === 0 && <p>Aún no hay registros de manejo.</p>}
      <ul className="herd-list">{history.data?.records.map((item) => <li key={item.id}>
        <strong>{item.kind === 'count' ? `Conteo · ${item.head_count.toLocaleString('es-PE')} animales` : 'Observación'}</strong>
        {item.kind === 'observation' && <p>{item.text}</p>}
        <p>Observado el <time dateTime={item.observed_at}>{dateFormat.format(new Date(item.observed_at))}</time></p>
        <p>Registrado el <time dateTime={item.created_at}>{dateFormat.format(new Date(item.created_at))}</time></p>
      </li>)}</ul>
      <div className="herd-form-actions">
        {cursor && <button className="button" onClick={() => setCursor(null)}>Primera página</button>}
        {history.data?.next_cursor && <button className="button" onClick={() => setCursor(history.data?.next_cursor ?? null)}>Siguiente</button>}
      </div>
    </section>
  </>
}
