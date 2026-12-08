import { useState } from 'react'
import { Link } from 'react-router'
import { useQuery } from '@tanstack/react-query'
import { domainUrl, request } from '../../api/http'
import { useHerds, type Herd } from '../herds/domain'
import type { parseGeometry } from '../herds/geometry'
import { GeometryView } from '../herds/Territory'
import { planningError } from './api'

export type Territory = {
  id: string; version: string; name: string; archived_at: string | null
  geometry: ReturnType<typeof parseGeometry>; herd_id?: string | null; zone_id?: string | null
}
type Collection = 'zones' | 'routes'
type Page = { next_cursor: string | null } & Partial<Record<Collection, Territory[]>>
const path = (collection: Collection) => '/v1/' + collection

function More({ cursor, next, change }: { cursor: string | null; next?: string | null; change: (value: string | null) => void }) {
  return <>{cursor && <button type="button" className="button" onClick={() => change(null)}>Primeras opciones</button>}
    {next && <button type="button" className="button" onClick={() => change(next)}>Más opciones</button>}</>
}

function Choice<T extends Herd | Territory>({ collection, label, items, value, change, load, reason }: {
  collection: Collection | 'herds'; label: string; items: T[]; value?: Pick<T, 'id' | 'version'>;
  change: (item?: T) => void; load: { isPending: boolean; error: unknown; refetch: () => unknown }
  reason?: (item: T) => string | undefined
}) {
  const [showGeometry, setShowGeometry] = useState(false)
  const [selected, setSelected] = useState<T>()
  const current = items.find((item) => item.id === value?.id) ?? selected
  const [consulting, setConsulting] = useState(false)
  const [review, setReview] = useState<T>()
  const [error, setError] = useState<unknown>()
  async function refresh() {
    setConsulting(true)
    setError(undefined)
    try { await load.refetch() }
    finally { setConsulting(false) }
  }
  return <div className="plan-choice">
    <label>{label}
      <select value={value?.id ?? ''} onChange={(event) => {
        const next = items.find((item) => item.id === event.target.value)
        setSelected(next)
        setReview(undefined)
        change(next)
      }}>
        <option value="">{reason ? 'Sin recorrido' : 'Elige una opción'}</option>
        {value && !items.some((item) => item.id === value.id) && <option value={value.id}>{selected?.name ?? 'Selección actual'}</option>}
        {items.map((item) => <option key={item.id} value={item.id}>{item.name}{reason?.(item) ? ' · vínculo incompatible' : ''}
          {'head_count' in item ? ' · ' + (item.head_count === null ? 'cantidad desconocida' : item.head_count + ' cabezas') : ''}</option>)}
      </select>
    </label>
    {load.isPending && <p role="status">Cargando opciones…</p>}
    {Boolean(load.error) && <><p role="alert">{planningError(load.error)}</p><button type="button" className="button" onClick={() => void refresh()}>Recargar opciones</button></>}
    {!load.isPending && !load.error && !items.length && <p>No hay registros activos en esta página.</p>}
    {value && <><p>Revisión elegida {value.version}</p>
      {current && reason?.(current) && <p role="alert">{reason(current)}</p>}
      <button type="button" className="button" disabled={consulting} onClick={async () => {
        setConsulting(true)
        setReview(undefined)
        setError(undefined)
        try {
          setReview(await request<T>('/v1/' + collection + '/' + value.id, { urlFor: domainUrl }))
        } catch (failure) { setError(failure) }
        finally { setConsulting(false) }
      }}>Consultar revisión vigente</button>
      {Boolean(error) && <p role="alert">{planningError(error)}</p>}
      {review && <div aria-live="polite"><p>{review.name} · revisión {review.version} · {review.archived_at ? 'Archivado' : 'Activo'}</p>
        {reason?.(review) && <p>{reason(review)}</p>}
        {!review.archived_at && !reason?.(review) && <button type="button" className="button" onClick={() => {
          setSelected(review)
          change(review)
          setReview(undefined)
        }}>Confirmar referencia vigente</button>}
      </div>}
    </>}
    {current && 'geometry' in current && <details onToggle={(event) => {
      const open = event.currentTarget.open
      setShowGeometry(open)
    }}><summary>Ver trazo de {current.name}</summary>
      {reason && <p>Recorrido declarado. {current.herd_id ? 'Vinculado a un rebaño. ' : ''}{current.zone_id ? 'Vinculado a una pastura.' : ''}</p>}
      {showGeometry && <GeometryView geometry={current.geometry} />}
    </details>}
  </div>
}
export function HerdChoice({ value, change }: { value?: Pick<Herd, 'id' | 'version'>; change: (item?: Pick<Herd, 'id' | 'version'>) => void }) {
  const [cursor, setCursor] = useState<string | null>(null)
  const load = useHerds(cursor, '')
  return <div><Choice collection="herds" label="Rebaño" items={load.data?.herds ?? []} value={value} load={load}
    change={(item) => change(item && { id: item.id, version: item.version })} />
    {load.isSuccess && !load.data.herds.length && !cursor && <Link to="/rebano/nuevo">Registrar un rebaño</Link>}
    <More cursor={cursor} next={load.data?.next_cursor} change={setCursor} /></div>
}

export function TerritoryChoice({ collection, value, change, herd, zone }: {
  collection: Collection; value?: Pick<Territory, 'id' | 'version'>; change: (item?: Pick<Territory, 'id' | 'version'>) => void
  herd?: string; zone?: string
}) {
  const [cursor, setCursor] = useState<string | null>(null)
  const load = useQuery({
    queryKey: ['domain', collection, 'collection', cursor],
    queryFn: ({ signal }) => request<Page>(path(collection), {
      urlFor: domainUrl, signal, query: { limit: 20, ...(cursor ? { after: cursor } : {}) },
    }),
  })
  const reason = collection === 'routes' ? (item: Territory) =>
    (item.herd_id && item.herd_id !== herd) || (item.zone_id && item.zone_id !== zone)
      ? 'Este recorrido está vinculado a otro rebaño o pastura. Revisa las referencias antes de evaluar.' : undefined : undefined
  return <div><Choice collection={collection} label={reason ? 'Recorrido opcional' : 'Pastura'} items={load.data?.[collection] ?? []}
    value={value} load={load} reason={reason} change={(item) => change(item && { id: item.id, version: item.version })} />
    {collection === 'zones' && load.isSuccess && !load.data.zones?.length && !cursor && <Link to="/rebano/pasturas">Ir a Pasturas</Link>}
    <More cursor={cursor} next={load.data?.next_cursor} change={setCursor} /></div>
}

