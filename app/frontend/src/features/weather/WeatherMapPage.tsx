import { useState, type FormEvent } from 'react'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, ArrowRight } from 'lucide-react'
import { Link, useSearchParams } from 'react-router'
import type { Forecast, Grid, LonLat } from '../../api/contracts'
import { mocksEnabled } from '../../api/http'
import { LocalCopy } from '../../app/local-drafts'
import { Feedback, QueryError, WeatherMetrics } from './WeatherHome'
import { pilotDomain, samplePoint } from './fixtures-config'
import { useWeatherCatalog, weatherQueries } from './queries'
import { limaDate, windDirection } from './presentation'
import { availableFrames, centerCoverage, gridVariables, layerValue, missingColor, scales,
  worldBounds, type WeatherLayer } from './map-data'
import { GeoMap } from './GeoMap'
import { WeatherLayers } from './WeatherLayers'

function PointForm({ onSelect }: { onSelect: (point: LonLat) => void }) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    onSelect([Number(fields.get('lon')), Number(fields.get('lat'))])
  }
  return <form className="map-controls" onSubmit={submit}>
    <label>Latitud<input name="lat" type="number" required min="-90" max="90" step="any" defaultValue={samplePoint[1]} /></label>
    <label>Longitud<input name="lon" type="number" required min="-180" max="180" step="any" defaultValue={samplePoint[0]} /></label>
    <button className="button" type="submit">Consultar</button>
  </form>
}

function PointResult({ forecast, validAt, point, fixture }: {
  forecast: Forecast; validAt: string; point?: LonLat; fixture?: string
}) {
  const query = useQuery(weatherQueries.point(point ? forecast.forecast_id : '', {
    coordinates: point ?? samplePoint, valid_at: validAt,
  }, fixture))
  const hour = query.data?.series.find((item) => item.valid_at === validAt)
  const cell = query.data?.cell
  const direction = hour?.values && windDirection(hour.values.U, hour.values.V)
  if (!point) return <p>Selecciona un punto en el mapa o ingresa sus coordenadas.</p>
  return <>
    <p>Lat. {point[1].toFixed(5)} · Lon. {point[0].toFixed(5)}</p>
    {query.isError ? <QueryError error={query.error} retry={() => void query.refetch()} />
      : query.isPending ? <p role="status">Consultando el punto…</p>
      : hour?.availability === 'available' && cell ? <>
        <p>Celda más cercana · {cell[1]}°, {cell[0]}° · {limaDate(validAt)} · Lima</p>
        <WeatherMetrics fields={hour.values} />
        <p>{direction == null ? 'Dirección del viento sin dato o en calma.' : 'Viento desde ' + direction + '° respecto al norte.'}</p>
        <p>{forecast.source} · Con cobertura. El valor de la celda puede diferir de las condiciones de la parcela.</p>
      </> : <Feedback title={hour?.availability === 'no_coverage' ? 'Sin cobertura en el punto' : 'Celda sin datos'}
        detail={hour?.reason ?? 'El servicio no entregó valores para estas coordenadas y hora.'} />}
  </>
}

type HistoricalGrid = { forecast: Forecast; validAt: string; grid: Grid }

function Viewer({ frames, fixture, copy }: {
  frames: ReturnType<typeof availableFrames>; fixture?: string; copy: (selection: HistoricalGrid) => void
}) {
  const [params, setParams] = useSearchParams()
  const selectedIndex = frames.findIndex(({ forecast, validAt }) =>
    forecast.forecast_id === params.get('bloque') && validAt === params.get('hora'))
  const unavailableHour = selectedIndex < 0 && (params.has('bloque') || params.has('hora'))
  const index = Math.max(0, selectedIndex)
  const { forecast, validAt } = frames[index]
  const [point, setPoint] = useState<LonLat>()
  const [variable, setVariable] = useState<WeatherLayer>('T')
  const grid = useQuery({ ...weatherQueries.grid(forecast.forecast_id,
    { bbox: forecast.grid.bbox ?? worldBounds, valid_at: validAt, variables: gridVariables }, fixture),
    enabled: !unavailableHour })
  const data = grid.data
  const coverage = data && centerCoverage(data)
  const scale = scales[variable]
  const counts = data && data.lat.reduce((total, _, row) => total + data.lon.filter(
    (__, column) => layerValue(data, variable, row, column) !== null,
  ).length, 0)
  function choose(next: number) {
    const frame = frames[next]
    if (frame) setParams((previous) => {
      const updated = new URLSearchParams(previous)
      updated.set('bloque', frame.forecast.forecast_id)
      updated.set('hora', frame.validAt)
      return updated
    }, { replace: true })
  }
  if (unavailableHour) return <section className="surface map-panel">
    <Feedback title="Hora del enlace no disponible" detail="Esa selección no figura en el catálogo meteorológico." />
    <div><button className="button" onClick={() => choose(0)}>Ir a la primera hora disponible</button></div>
  </section>
  return <>
    <section className="surface map-panel" aria-label="Visor de grilla meteorológica">
      <div className="map-controls map-toolbar">
        <label>Hora válida en Lima<select value={index} onChange={(event) => choose(Number(event.target.value))}>
          {frames.map(({ forecast: block, validAt: hour }, i) =>
            <option key={block.forecast_id + hour} value={i}>{limaDate(hour, true)} · {block.model ?? block.source}</option>)}
        </select></label>
        <div className="map-hour-buttons">
          <button className="button" disabled={index === 0} onClick={() => choose(index - 1)} aria-label="Anterior" title="Anterior"><ArrowLeft size={20} aria-hidden="true" /></button>
          <button className="button" disabled={index === frames.length - 1} onClick={() => choose(index + 1)} aria-label="Siguiente" title="Siguiente"><ArrowRight size={20} aria-hidden="true" /></button>
        </div>
        <label>Capa<select value={variable} onChange={(event) => setVariable(event.target.value as WeatherLayer)}>
          {Object.entries(scales).map(([key, value]) => <option key={key} value={key}>{value.name}</option>)}
        </select></label>
      </div>
      {forecast.mode === 'historical' && <p className="map-context">
        {forecast.model} · Insumo GFS oficial 2024 · Grilla WRF de {forecast.grid.resolution_km} km
      </p>}
      {forecast.freshness === 'stale' && <p className="stale" role="status">Pronóstico desactualizado</p>}
      <GeoMap center={samplePoint} bounds={coverage} selected={point} onSelect={setPoint}>
        {data && <WeatherLayers grid={data} variable={variable} />}
      </GeoMap>
      {grid.isError && <QueryError error={grid.error} retry={() => void grid.refetch()} />}
      {grid.isPending && <p role="status">Cargando grilla meteorológica…</p>}
      {data && <div className="map-legend">
        <h2>{scale.name} ({scale.unit})</h2>
        <ul aria-label="Escala y valores faltantes">
          {scale.colors.map((color, i) => <li key={color}><span style={{ background: color }} aria-hidden="true" />
            {i === 0 ? '< ' + scale.thresholds[0]
              : i === scale.thresholds.length ? '≥ ' + scale.thresholds[i - 1]
              : scale.thresholds[i - 1] + ' a < ' + scale.thresholds[i]}</li>)}
          <li><span style={{ background: missingColor }} aria-hidden="true" />Sin dato</li>
        </ul>
        <p>{forecast.source} · <time dateTime={validAt}>{limaDate(validAt)} · Lima</time></p>
        <p>{data.shape.join(' × ')} celdas · {forecast.grid.resolution_km == null ? 'Resolución sin informar' : 'Resolución ' + forecast.grid.resolution_km + ' km'} · {counts} de {data.shape[0] * data.shape[1]} con dato</p>
        {(!counts || data.reason) && <p role="status">{data.reason ?? 'La capa no contiene datos en la cobertura consultada.'}</p>}
        {coverage && (data.shape[0] < 2 || data.shape[1] < 2) && <p>La grilla carece de ejes suficientes para dibujar límites de celda. Puedes consultar el punto.</p>}
        {!mocksEnabled && forecast.mode === 'historical' && <button type="button" className="button"
          onClick={() => copy({ forecast, validAt, grid: data })}>Seleccionar esta grilla para guardar</button>}
      </div>}
    </section>
    <section className="surface map-panel" aria-labelledby="point-title">
      <h2 id="point-title">Consulta por punto</h2>
      <PointForm onSelect={setPoint} />
      <div aria-live="polite"><PointResult forecast={forecast} validAt={validAt} point={point} fixture={fixture} /></div>
    </section>
    {forecast.warnings.length > 0 && <aside className="surface map-panel"><h2>Advertencias</h2>
      <ul>{forecast.warnings.map((warning) => <li key={warning}>{warning}</li>)}</ul></aside>}
    <details className="surface map-panel">
      <summary>Procedencia y cobertura</summary>
      <dl className="map-provenance">
        <div><dt>Dominio</dt><dd>{pilotDomain}</dd></div>
        <div><dt>Modo</dt><dd>{{ live: 'En vivo', historical: 'Histórico', demo: 'Demostración' }[forecast.mode]}</dd></div>
        <div><dt>Vigencia</dt><dd>{{ current: 'Vigente', stale: 'Desactualizado', historical: 'Histórico' }[forecast.freshness]}</dd></div>
        <div><dt>Disponibilidad del bloque</dt><dd>Disponible</dd></div>
        <div><dt>Fuente y tipo</dt><dd>{forecast.source} · {forecast.field_source}</dd></div>
        <div><dt>Modelo / versión</dt><dd>{forecast.model ?? 'Sin informar'} / {forecast.version}</dd></div>
        <div><dt>Snapshot</dt><dd>{forecast.snapshot_id ?? 'Sin informar'}</dd></div>
        <div><dt>Huella de insumo</dt><dd>{forecast.input_hash ?? 'Sin informar'}</dd></div>
        <div><dt>Emisión</dt><dd>{forecast.issued_at ? limaDate(forecast.issued_at) + ' · Lima' : 'Sin informar'}</dd></div>
        <div><dt>Adquisición</dt><dd>{forecast.acquired_at ? limaDate(forecast.acquired_at) + ' · Lima' : 'Sin informar'}</dd></div>
        <div><dt>Grilla</dt><dd>{forecast.grid.id}</dd></div>
        <div><dt>Límites de centros (O, S, E, N)</dt><dd>{coverage?.map((value) => value.toFixed(5)).join(', ') ?? 'Sin cobertura de grilla'}</dd></div>
      </dl>
    </details>
  </>
}

function SavedGrid({ copy }: { copy: HistoricalGrid }) {
  const [variable, setVariable] = useState<WeatherLayer>('T')
  const scale = scales[variable]
  return <>
    <p>Grilla histórica del {limaDate(copy.validAt)} · Lima. {copy.forecast.model} · {copy.forecast.source}.</p>
    <label>Capa<select value={variable} onChange={(event) => setVariable(event.target.value as WeatherLayer)}>
      {Object.entries(scales).map(([key, value]) => <option key={key} value={key}>{value.name}</option>)}
    </select></label>
    <GeoMap center={samplePoint} bounds={centerCoverage(copy.grid)} showTiles={false}>
      <WeatherLayers grid={copy.grid} variable={variable} />
    </GeoMap>
    <p>{scale.name} ({scale.unit}) · {copy.grid.shape.join(' × ')} celdas.</p>
    <div className="map-legend"><ul aria-label="Escala y valores faltantes">
      {scale.colors.map((color, index) => <li key={color}><span style={{ background: color }} aria-hidden="true" />
        {index === 0 ? '< ' + scale.thresholds[0]
          : index === scale.thresholds.length ? '≥ ' + scale.thresholds[index - 1]
            : scale.thresholds[index - 1] + ' a < ' + scale.thresholds[index]}</li>)}
      <li><span style={{ background: missingColor }} aria-hidden="true" />Sin dato</li>
    </ul></div>
  </>
}

export default function WeatherMapPage() {
  const [selected, setSelected] = useState<HistoricalGrid>()
  const { catalog, fixture, mode } = useWeatherCatalog()
  const frames = availableFrames(catalog.data?.forecasts ?? [])
  const unavailable = catalog.data?.forecasts.filter((block) => block.coverage !== 'available') ?? []
  return <div className="weather-map">
    <div className="page-intro">
      <h1>Mapa meteorológico</h1>
      <p>Cordillera Blanca · {{ live: 'En vivo', historical: 'Replay histórico', demo: 'Demostración' }[mode]}</p>
    </div>
    {mocksEnabled && <div className="simulation"><p><strong>Datos simulados.</strong> Solo para probar la aplicación.</p>
      <Link to="/ajustes">Ver escenarios</Link></div>}
    {catalog.isError ? <QueryError error={catalog.error} retry={() => void catalog.refetch()} />
      : catalog.isPending ? <p role="status">Cargando horas disponibles…</p>
      : frames.length ? <Viewer key={fixture ?? mode} frames={frames} fixture={fixture} copy={setSelected} />
      : <Feedback title="Sin horas disponibles" detail="El catálogo no ofrece horas consultables para este dominio y modo." />}
    {selected && <p>Hora elegida para copiar: {limaDate(selected.validAt)} · Lima.</p>}
    {!mocksEnabled && <LocalCopy slot="weather:grid" value={selected}>
      {(copy) => <SavedGrid key={copy.forecast.forecast_id + copy.validAt} copy={copy} />}
    </LocalCopy>}
    {unavailable.length > 0 && <section className="surface map-panel"><h2>Horas no disponibles</h2>
      <ul>{unavailable.map((block) => <li key={block.forecast_id}>{limaDate(block.valid_from)} · Lima · {block.unavailable_reason
        ?? (block.coverage === 'no_coverage' ? 'Sin cobertura' : 'Contexto insuficiente')}</li>)}</ul></section>}
  </div>
}
