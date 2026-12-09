import { errorText, message } from '../../i18n/runtime'
import { useLocale } from '../../i18n/LocaleProvider'
import { LocalDraftControls } from '../../app/local-drafts'
import { useState, type FormEvent } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router'
import { domainUrl, request } from '../../api/http'
import { uuidV4, validName } from './domain'
import { changesFor, domainFailure, useDomainWrite } from './domain-write'
import { parseGeometry, type TerritoryKind } from './geometry'
import { Geofence } from '../geofence/Geofence'
import { GeometryView } from './Territory'

type Geometry = ReturnType<typeof parseGeometry>
type Entry = { id: string; name: string; archived_at: string | null }
type Territory = Entry & { geometry: Geometry; version: string; herd_id?: string | null; zone_id?: string | null }
type Collection = 'herds' | 'zones' | 'routes'
type Page<T> = { next_cursor: string | null } & Partial<Record<Collection, T[]>>
const pathFor = (collection: Collection) => '/v1/' + collection

function usePage<T>(collection: Collection, cursor: string | null) {
  return useQuery({
    queryKey: ['domain', collection, 'collection', cursor],
    queryFn: ({ signal }) => request<Page<T>>(pathFor(collection), {
      signal, urlFor: domainUrl, query: { limit: 20, ...(cursor ? { after: cursor } : {}) },
    }),
  })
}

export function LinkChoice({ collection, value, onChange }: {
  collection: 'herds' | 'zones'; value: string; onChange: (value: string) => void
}) {
  const { t } = useLocale()
  const [cursor, setCursor] = useState<string | null>(null)
  const query = usePage<Entry>(collection, cursor)
  const items = query.data?.[collection] ?? []
  const label = collection === 'herds' ? 'Rebaño vinculado' : 'Pastura vinculada'
  return <div>
    <label>{label}{' '}{t('herds.realTerritory.opcional')}{' '}<select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">{t('herds.realTerritory.sinVinculo')}</option>
        {value && !items.some((item) => item.id === value) && <option value={value}>{t('herds.realTerritory.seleccionActual')}{' '}{value}</option>}
        {items.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
      </select>
    </label>
    {query.isPending && <p role="status">{t('herds.realTerritory.cargandoOpciones')}</p>}
    {query.isError && <><p role="alert">{domainFailure(query.error, t)}</p><button type="button" className="button" onClick={() => void query.refetch()}>{t('herds.realTerritory.recargarOpciones')}</button></>}
    <div className="herd-form-actions">
      {cursor && <button type="button" className="button" onClick={() => setCursor(null)}>{t('herds.realTerritory.primerasOpciones')}</button>}
      {query.data?.next_cursor && <button type="button" className="button" onClick={() => setCursor(query.data?.next_cursor ?? null)}>{t('herds.realTerritory.masOpciones')}</button>}
    </div>
  </div>
}

function TerritoryEditor({ kind, current, archive, refresh, close, saved }: {
  kind: TerritoryKind; current?: Territory; archive: boolean
  refresh: () => Promise<Territory | undefined>; close: () => void; saved: (id: string) => void
}) {
  const { t } = useLocale()
  const [name, setName] = useState(current?.name ?? '')
  const [version, setVersion] = useState(current?.version)
  const [herd, setHerd] = useState(current?.herd_id ?? '')
  const [zone, setZone] = useState(current?.zone_id ?? '')
  const [replaceGeometry, setReplaceGeometry] = useState(!current)
  const [coordinates, setCoordinates] = useState(() => {
    if (!current) return ''
    const { geometry } = current
    const points = geometry.type === 'LineString' ? geometry.coordinates : geometry.coordinates[0].slice(0, -1)
    return points.map((point) => point.join(', ')).join('\n')
  })
  const [preview, setPreview] = useState<Geometry>()
  const [error, setError] = useState<Error>()
  const [notice, setNotice] = useState<Error>()
  const [reviewing, setReviewing] = useState(false)
  const save = useDomainWrite((receipt) => saved((receipt as Entry).id))
  const geometry = current?.geometry
  const canEditGeometry = !geometry || (geometry.type === 'LineString'
    ? geometry.coordinates.length <= 100
    : geometry.coordinates.length === 1 && geometry.coordinates[0].length <= 101)

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!archive && !validName(name)) { setError(message('herds.realTerritory.error1')); return }
    setError(undefined)
    if (replaceGeometry && !preview && !archive) {
      try { setPreview(parseGeometry(kind, coordinates)) }
      catch (err) { setError(err as Error) }
      return
    }
    const path = pathFor(kind === 'pastures' ? 'zones' : 'routes')
    save.send(() => {
      const fields = {
        name: name.trim(), ...(preview ? { geometry: preview } : {}),
        ...(kind === 'routes' ? { herd_id: herd || null, zone_id: zone || null } : {}),
      }
      return current && version ? {
        path: path + '/' + current.id, method: 'PUT',
        body: changesFor(version, archive ? { archived: true } : fields),
      } : { path, body: { id: crypto.randomUUID(), ...fields } }
    })
  }

  async function review() {
    setReviewing(true)
    const fresh = current ? await refresh() : undefined
    setReviewing(false)
    if (current && !fresh) { setError(message('herds.realTerritory.error2')); return }
    if (fresh) {
      setVersion(fresh.version)
      const latest = fresh.geometry
      if (latest.type === 'Polygon' ? latest.coordinates.length > 1 || latest.coordinates[0].length > 101 : latest.coordinates.length > 100) {
        setReplaceGeometry(false)
        setPreview(undefined)
      }
    }
    save.review()
    setNotice(message('herds.realTerritory.notice1'))
  }

  return <form className="herd-form herd-editor" onSubmit={submit}>
    <h3>{archive ? t('herds.realTerritory.archivar') : current ? t('herds.realTerritory.editar') : t('herds.realTerritory.registrar')} {kind === 'pastures' ? t('herds.realTerritory.pastura') : t('herds.realTerritory.recorrido')}</h3>
    {archive ? <p>{t('herds.realTerritory.elRegistroQuedaraArchivadoSu')}</p> : <>
      <fieldset disabled={save.locked || reviewing}>
        <LocalDraftControls slot={`territory:${kind}:${current?.id ?? 'new'}`}
          value={{ name, version, herd, zone, replaceGeometry, coordinates }}
          restore={(saved) => {
            setName(saved.name)
            setVersion(saved.version)
            setHerd(saved.herd)
            setZone(saved.zone)
            setReplaceGeometry(saved.replaceGeometry)
            setCoordinates(saved.coordinates)
            setPreview(undefined)
          }} />
        <label>{t('herds.realTerritory.nombre')}<input required value={name} onChange={(e) => setName(e.target.value)} aria-describedby={error ? 'territory-write-error' : undefined} /></label>
        {current && canEditGeometry && <label className="herd-check"><input type="checkbox" checked={replaceGeometry}
          onChange={(e) => { setReplaceGeometry(e.target.checked); setPreview(undefined) }} />{t('herds.realTerritory.editarCoordenadas')}</label>}
        {!canEditGeometry && <p>{t('herds.realTerritory.elEditorAdmiteHasta100')}</p>}
        {replaceGeometry && <label>{t('herds.realTerritory.vertices')}{' '}<textarea required rows={5} aria-describedby="territory-coordinate-help" value={coordinates}
            onChange={(e) => { setCoordinates(e.target.value); setPreview(undefined) }} />
        </label>}
        {replaceGeometry && <p id="territory-coordinate-help">{t('herds.realTerritory.longitudLatitudEnGradosDecimales')}</p>}
        {kind === 'routes' && <>
          <LinkChoice collection="herds" value={herd} onChange={setHerd} />
          <LinkChoice collection="zones" value={zone} onChange={setZone} />
        </>}
      </fieldset>
      {preview && <section aria-label={t('herds.realTerritory.previsualizacionDeGeometria')}><GeometryView geometry={preview} /></section>}
    </>}
    {notice && <p role="status">{errorText(notice, t)}</p>}
    {error && <p role="alert" id="territory-write-error">{errorText(error, t)}</p>}
    {save.error && <p role="alert">{domainFailure(save.error, t)}</p>}
    <div className="herd-form-actions">
      <button type="button" className="button" disabled={save.isPending || reviewing} onClick={close}>{t('herds.realTerritory.cancelar')}</button>
      {save.rejected && <button type="button" className="button" disabled={reviewing} onClick={() => void review()}>{t('herds.realTerritory.revisarBorrador')}</button>}
      {!save.rejected && <button className="button herd-primary" disabled={save.isPending || reviewing || (!!current?.archived_at && !save.locked)}>
        {save.isPending ? t('herds.realTerritory.guardando') : save.isError ? t('herds.realTerritory.repetirSolicitud') : archive ? t('herds.realTerritory.confirmarArchivo')
          : replaceGeometry && !preview ? t('herds.realTerritory.revisarTrazo') : t('herds.realTerritory.guardar')}
      </button>}
    </div>
  </form>
}

export default function RealTerritory({ kind }: { kind: TerritoryKind }) {
  const { t } = useLocale()
  const collection = kind === 'pastures' ? 'zones' : 'routes'
  const title = kind === 'pastures' ? 'Pasturas' : 'Recorridos guardados'
  const [params, setParams] = useSearchParams()
  const id = params.get('registro')
  const [cursor, setCursor] = useState<string | null>(null)
  const [action, setAction] = useState<'new' | 'edit' | 'archive'>()
  const [notice, setNotice] = useState<Error>()
  const list = usePage<Territory>(collection, cursor)
  const detail = useQuery({
    queryKey: ['domain', collection, 'detail', id],
    queryFn: ({ signal }) => request<Territory>(pathFor(collection) + '/' + id, { signal, urlFor: domainUrl }),
    enabled: !!id && uuidV4.test(id),
  })
  const current = detail.data
  const query = id ? detail : list
  function select(value?: string) {
    setParams((previous) => {
      const next = new URLSearchParams(previous)
      if (value) next.set('registro', value)
      else next.delete('registro')
      return next
    })
    setAction(undefined)
    setNotice(undefined)
  }

  return <><section className="herd-panel" aria-labelledby="real-territory-heading">
    <header className="herd-panel-header">
      <div><h2 id="real-territory-heading">{title}</h2>
        <p>{kind === 'pastures' ? t('herds.realTerritory.limitesDeUsoPastoralDeclarados') : t('herds.realTerritory.trazosManualesDeCaminosDeclarados')}</p></div>
      {!id && !action && <button className="button herd-primary" onClick={() => { setNotice(undefined); setAction('new') }}>
        {kind === 'pastures' ? t('herds.realTerritory.registrarPastura') : t('herds.realTerritory.registrarRecorrido')}
      </button>}
    </header>
    {notice && <p role="status" className="herd-notice">{errorText(notice, t)}</p>}
    {id && !action && <button className="button" onClick={() => select()}>{t('herds.realTerritory.volverAlListado')}</button>}
    {id && !uuidV4.test(id) ? <p role="alert">{t('herds.realTerritory.elIdentificadorTerritorialEsInvalido')}</p> : <>
      {query.isPending && action !== 'new' && <p role="status">{t('herds.realTerritory.cargandoTerritorio')}</p>}
      {query.isError && <><p role="alert">{domainFailure(query.error, t)}</p><button className="button" onClick={() => void query.refetch()}>{t('herds.realTerritory.volverAIntentar')}</button></>}
    </>}
    {current && <section className="herd-editor" aria-label={t('herds.realTerritory.detalleTerritorial')}>
      <h3>{current.name}</h3>
      <p>{current.archived_at ? t('herds.realTerritory.archivado') : t('herds.realTerritory.activo')}{' '}{t('herds.realTerritory.geometriaManual')}</p>
      {!action && <GeometryView geometry={current.geometry} />}
      {current.herd_id && <p><Link to={'/rebano/' + current.herd_id}>{t('herds.realTerritory.consultarRebanoVinculado')}</Link></p>}
      {current.zone_id && <p><Link to={'/rebano/pasturas?registro=' + current.zone_id}>{t('herds.realTerritory.consultarPasturaVinculada')}</Link></p>}
      {!current.archived_at && !action && <div className="herd-form-actions">
        <button className="button" onClick={() => setAction('edit')}>{t('herds.realTerritory.editar')}</button>
        <button className="button" onClick={() => setAction('archive')}>{t('herds.realTerritory.archivar')}</button>
      </div>}
    </section>}
    {action && (action === 'new' || current) && <TerritoryEditor key={id ?? 'new'} kind={kind}
      current={action === 'new' ? undefined : current} archive={action === 'archive'}
      refresh={async () => { const result = await detail.refetch(); return result.isSuccess ? result.data : undefined }}
      close={() => setAction(undefined)} saved={(savedId) => { select(savedId); setCursor(null); setNotice(message('herds.realTerritory.notice2')) }} />}
    {!id && !action && list.data && <>
      {!list.data[collection]?.length && <p>{t('herds.realTerritory.aunNoHayRegistrosEn')}</p>}
      <ul className="herd-list">{list.data[collection]?.map((entry) => <li key={entry.id}>
        <button className="herd-row" onClick={() => select(entry.id)}>{entry.name}</button>
      </li>)}</ul>
      <div className="herd-form-actions">
        {cursor && <button className="button" onClick={() => setCursor(null)}>{t('herds.realTerritory.primeraPagina')}</button>}
        {list.data.next_cursor && <button className="button" onClick={() => setCursor(list.data?.next_cursor ?? null)}>{t('herds.realTerritory.siguiente')}</button>}
      </div>
    </>}
  </section>
    {kind === 'pastures' && <Geofence pasture={current} />}</>
}
