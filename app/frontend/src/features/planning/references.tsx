import { useLocale } from '../../i18n/LocaleProvider'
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
  const { t } = useLocale()
  return <>{cursor && <button type="button" className="button" onClick={() => change(null)}>{t('planning.references.primerasOpciones')}</button>}
    {next && <button type="button" className="button" onClick={() => change(next)}>{t('planning.references.masOpciones')}</button>}</>
}

function Choice<T extends Herd | Territory>({ collection, label, items, value, change, load, reason }: {
  collection: Collection | 'herds'; label: string; items: T[]; value?: Pick<T, 'id' | 'version'>;
  change: (item?: T) => void; load: { isPending: boolean; error: unknown; refetch: () => unknown }
  reason?: (item: T) => string | undefined
}) {
  const { t } = useLocale()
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
        <option value="">{reason ? t('planning.references.sinRecorrido') : t('planning.references.eligeUnaOpcion')}</option>
        {value && !items.some((item) => item.id === value.id) && <option value={value.id}>{selected?.name ?? t('planning.references.seleccionActual')}</option>}
        {items.map((item) => <option key={item.id} value={item.id}>{item.name}{reason?.(item) ? t('planning.references.vinculoIncompatible') : ''}
          {'head_count' in item ? ' · ' + (item.head_count === null ? t('planning.references.unknownCount') : t(item.head_count === 1 ? 'planning.references.headOne' : 'planning.references.headOther', { count: item.head_count })) : ''}</option>)}
      </select>
    </label>
    {load.isPending && <p role="status">{t('planning.references.cargandoOpciones')}</p>}
    {Boolean(load.error) && <><p role="alert">{planningError(load.error, t)}</p><button type="button" className="button" onClick={() => void refresh()}>{t('planning.references.recargarOpciones')}</button></>}
    {!load.isPending && !load.error && !items.length && <p>{t('planning.references.noHayRegistrosActivosEn')}</p>}
    {value && <><p>{t('planning.references.revisionElegida')}{' '}{value.version}</p>
      {current && reason?.(current) && <p role="alert">{reason(current)}</p>}
      <button type="button" className="button" disabled={consulting} onClick={async () => {
        setConsulting(true)
        setReview(undefined)
        setError(undefined)
        try {
          setReview(await request<T>('/v1/' + collection + '/' + value.id, { urlFor: domainUrl }))
        } catch (failure) { setError(failure) }
        finally { setConsulting(false) }
      }}>{t('planning.references.consultarRevisionVigente')}</button>
      {Boolean(error) && <p role="alert">{planningError(error, t)}</p>}
      {review && <div aria-live="polite"><p>{review.name}{' '}{t('planning.references.revision')}{' '}{review.version} · {review.archived_at ? t('planning.references.archivado') : t('planning.references.activo')}</p>
        {reason?.(review) && <p>{reason(review)}</p>}
        {!review.archived_at && !reason?.(review) && <button type="button" className="button" onClick={() => {
          setSelected(review)
          change(review)
          setReview(undefined)
        }}>{t('planning.references.confirmarReferenciaVigente')}</button>}
      </div>}
    </>}
    {current && 'geometry' in current && <details onToggle={(event) => {
      const open = event.currentTarget.open
      setShowGeometry(open)
    }}><summary>{t('planning.references.verTrazoDe')}{' '}{current.name}</summary>
      {reason && <p>{t('planning.references.recorridoDeclarado')}{' '}{current.herd_id ? t('planning.references.vinculadoAUnRebano') : ''}{current.zone_id ? t('planning.references.vinculadoAUnaPastura') : ''}</p>}
      {showGeometry && <GeometryView geometry={current.geometry} />}
    </details>}
  </div>
}
export function HerdChoice({ value, change }: { value?: Pick<Herd, 'id' | 'version'>; change: (item?: Pick<Herd, 'id' | 'version'>) => void }) {
  const { t } = useLocale()
  const [cursor, setCursor] = useState<string | null>(null)
  const load = useHerds(cursor, '')
  return <div><Choice collection="herds" label={t('planning.references.rebano')} items={load.data?.herds ?? []} value={value} load={load}
    change={(item) => change(item && { id: item.id, version: item.version })} />
    {load.isSuccess && !load.data.herds.length && !cursor && <Link to="/rebano/nuevo">{t('planning.references.registrarUnRebano')}</Link>}
    <More cursor={cursor} next={load.data?.next_cursor} change={setCursor} /></div>
}

export function TerritoryChoice({ collection, value, change, herd, zone }: {
  collection: Collection; value?: Pick<Territory, 'id' | 'version'>; change: (item?: Pick<Territory, 'id' | 'version'>) => void
  herd?: string; zone?: string
}) {
  const { t } = useLocale()
  const [cursor, setCursor] = useState<string | null>(null)
  const load = useQuery({
    queryKey: ['domain', collection, 'collection', cursor],
    queryFn: ({ signal }) => request<Page>(path(collection), {
      urlFor: domainUrl, signal, query: { limit: 20, ...(cursor ? { after: cursor } : {}) },
    }),
  })
  const reason = collection === 'routes' ? (item: Territory) =>
    (item.herd_id && item.herd_id !== herd) || (item.zone_id && item.zone_id !== zone)
      ? t('planning.references.incompatibleRoute') : undefined : undefined
  return <div><Choice collection={collection} label={reason ? t('planning.references.recorridoOpcional') : t('planning.references.pastura')} items={load.data?.[collection] ?? []}
    value={value} load={load} reason={reason} change={(item) => change(item && { id: item.id, version: item.version })} />
    {collection === 'zones' && load.isSuccess && !load.data.zones?.length && !cursor && <Link to="/rebano/pasturas">{t('planning.references.irAPasturas')}</Link>}
    <More cursor={cursor} next={load.data?.next_cursor} change={setCursor} /></div>
}
