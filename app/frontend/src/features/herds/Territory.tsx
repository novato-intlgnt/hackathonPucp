import { errorText, message } from '../../i18n/runtime'
import { useLocale } from '../../i18n/LocaleProvider'
import { lazy, Suspense, useEffect, useRef, useState, type FormEvent } from 'react'
import { ChevronRight, Plus } from 'lucide-react'
import { Geofence } from '../geofence/Geofence'
import { validName } from './domain'
import { parseGeometry, type TerritoryKind } from './geometry'

const TerritoryMap = lazy(() => import('./TerritoryMap'))
type Geometry = ReturnType<typeof parseGeometry>
type LocalRecord = {
  id: string
  name: string
  geometry: Geometry
  version: string
  source: 'manual'
  created_at: string
  updated_at: string
  archived_at: null
}

const synthetic = {
  pastures: { id: '44444444-4444-4444-8444-444444444444', name: 'Pastura de la ladera', coordinates: '-75.20,-12.08\n-75.19,-12.08\n-75.19,-12.07\n-75.20,-12.07' },
  routes: { id: '55555555-5555-4555-8555-555555555555', name: 'Camino a la ladera', coordinates: '-75.21,-12.09\n-75.20,-12.085\n-75.195,-12.075' },
}

function newRecord(id: string, name: string, geometry: Geometry): LocalRecord {
  const now = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')
  return { id, name, geometry, version: '1', source: 'manual', created_at: now, updated_at: now, archived_at: null }
}

const testRecords = {
  pastures: [newRecord(synthetic.pastures.id, synthetic.pastures.name, parseGeometry('pastures', synthetic.pastures.coordinates))],
  routes: [newRecord(synthetic.routes.id, synthetic.routes.name, parseGeometry('routes', synthetic.routes.coordinates))],
}

export function GeometryView({ geometry }: { geometry: Geometry }) {
  const { t } = useLocale()
  const rings = geometry.type === 'Polygon' ? geometry.coordinates.map((ring) => ring.slice(0, -1)) : [geometry.coordinates]
  const count = rings.reduce((total, ring) => total + ring.length, 0)
  const [show, setShow] = useState(false)
  return <>
    <p>{count}{' '}{t('herds.territory.verticesLongitudYLatitud')}</p>
    <Suspense fallback={<p role="status">{t('herds.territory.cargandoVistaCartogrFica')}</p>}><TerritoryMap geometry={geometry} /></Suspense>
    <details onToggle={(event) => setShow(event.currentTarget.open)}><summary>{t('herds.territory.consultarCoordenadas')}</summary>
      {show && rings.map((ring, index) => <div key={index}>
        {rings.length > 1 && <p>{index === 0 ? t('herds.territory.contornoExterior') : 'Hueco ' + index}</p>}
        <ol className="herd-vertices">{ring.map(([lon, lat], i) => <li key={i}>{lon}, {lat}</li>)}</ol>
      </div>)}
    </details>
  </>
}

export function DemoTerritory({ kind }: { kind: TerritoryKind }) {
  const { t } = useLocale()
  const pasture = kind === 'pastures'
  const title = pasture ? 'Pasturas' : 'Recorridos guardados'
  const action = pasture ? 'Dibujar pastura' : 'Trazar recorrido'
  const [selected, setSelected] = useState<LocalRecord>()
  const [editing, setEditing] = useState(false)
  const [name, setName] = useState('')
  const [coordinates, setCoordinates] = useState('')
  const [preview, setPreview] = useState<Geometry>()
  const [errors, setErrors] = useState<{ name?: Error; coordinates?: Error }>({})
  const [notice, setNotice] = useState<Error>()
  const editor = useRef<HTMLFormElement>(null)
  const detail = useRef<HTMLHeadingElement>(null)

  useEffect(() => {
    if (editing) editor.current?.querySelector('input')?.focus()
    if (selected) detail.current?.focus()
  }, [editing, selected])

  function inspect(event: FormEvent) {
    event.preventDefault()
    const next: typeof errors = {}
    if (!validName(name)) next.name = message('herds.territory.invalidName')
    let geometry: Geometry | undefined
    try { geometry = parseGeometry(kind, coordinates) }
    catch (error) { next.coordinates = error as Error }
    setErrors(next)
    setPreview(next.name ? undefined : geometry)
    if (next.name || next.coordinates) editor.current?.querySelector<HTMLInputElement>(next.name ? '#territory-name' : '#territory-coordinates')?.focus()
  }

  function confirm() {
    if (!preview) return
    const id = globalThis.crypto?.randomUUID?.()
    if (!id) { setNotice(message('herds.territory.notice1')); return }
    const record = newRecord(id, name.trim(), preview)
    testRecords[kind] = [...testRecords[kind], record]
    setSelected(record)
    setEditing(false)
    setNotice(message('herds.territory.notice2'))
  }

  function start() {
    setSelected(undefined)
    setName('')
    setCoordinates('')
    setPreview(undefined)
    setErrors({})
    setNotice(undefined)
    setEditing(true)
  }

  return <><section className="herd-panel" aria-labelledby="territory-heading">
    <header className="herd-panel-header">
      <div><h2 id="territory-heading">{title}</h2>
        <p>{pasture ? t('herds.territory.limitesDeUsoPastoralDeclarados') : t('herds.territory.trazosManualesParaRecordarCaminos')}</p>
      </div>
      {!editing && <button className="button herd-primary" onClick={start}><Plus size={19} aria-hidden="true" />{action}</button>}
    </header>
    <>
      <p className="herd-notice">{t('herds.territory.prototipoConGeometriasSinteticasLos')}</p>
      <p className="herd-context">{pasture ? t('herds.territory.elLimiteRepresentaUsoPastoral') : t('herds.territory.recorridoManualDeLaSimulacion')}</p>
      {notice && <p role="status" className="herd-notice">{errorText(notice, t)}</p>}
      {editing ? <form ref={editor} className="herd-form herd-editor" onSubmit={inspect} noValidate>
        <h3>{action}</h3>
        <label htmlFor="territory-name">{t('herds.territory.nombre')}{' '}<span>{t('herds.territory.obligatorio')}</span></label>
        <input id="territory-name" value={name} required aria-invalid={!!errors.name}
          aria-describedby={errors.name ? 'territory-name-error' : undefined} onChange={(event) => { setName(event.target.value); setPreview(undefined) }} />
        {errors.name && <p role="alert" id="territory-name-error" className="herd-field-error">{errorText(errors.name, t)}</p>}
        <label htmlFor="territory-coordinates">{t('herds.territory.vertices')}{' '}<span>{t('herds.territory.obligatorio')}</span></label>
        <textarea id="territory-coordinates" rows={5} required value={coordinates} aria-invalid={!!errors.coordinates}
          aria-describedby={errors.coordinates ? 'territory-help territory-coordinates-error' : 'territory-help'}
          onChange={(event) => { setCoordinates(event.target.value); setPreview(undefined) }} />
        <p id="territory-help">{t('herds.territory.escribeLongitudLatitudEnGrados')}{' '}{pasture ? t('herds.territory.alMenos3CerramosEl') : t('herds.territory.alMenos2')}</p>
        {errors.coordinates && <p role="alert" id="territory-coordinates-error" className="herd-field-error">{errorText(errors.coordinates, t)}</p>}
        <div className="herd-form-actions">
          <button type="button" className="button" onClick={() => {
            setCoordinates(synthetic[kind].coordinates)
            setPreview(undefined)
            setErrors({})
          }}>{t('herds.territory.cargarCoordenadasDeEjemplo')}</button>
          <button type="button" className="button" onClick={() => { setEditing(false); setNotice(message('herds.territory.notice3')) }}>{t('herds.territory.cancelar')}</button>
          <button className="button herd-primary">{t('herds.territory.revisarTrazo')}</button>
        </div>
        {preview && <section aria-label={t('herds.territory.previsualizacionDeGeometria')}>
          <p role="status">{t('herds.territory.trazoListoParaRevisarValidacion')}</p>
          <GeometryView geometry={preview} />
          <button type="button" className="button herd-primary" onClick={confirm}>{t('herds.territory.guardarEjemplo')}</button>
        </section>}
      </form> : selected ? <section className="herd-editor" aria-label={t('herds.territory.detalleTerritorial')}>
        <button className="button" onClick={() => { setSelected(undefined); setNotice(undefined) }}>{t('herds.territory.volverAlListado')}</button>
        <h3 ref={detail} tabIndex={-1}>{selected.name}</h3>
        <GeometryView geometry={selected.geometry} />
      </section> : <ul className="herd-list">
        {testRecords[kind].map((item) => <li key={item.id}>
          <button className="herd-row" onClick={() => setSelected(item)}>
            <span><strong>{item.name}</strong><span>{pasture ? t('herds.territory.limiteManual') : t('herds.territory.trazoManual')}</span></span><ChevronRight aria-hidden="true" size={20} />
          </button>
        </li>)}
      </ul>}
    </>
  </section>
    {pasture && <Geofence pasture={selected} />}</>
}
