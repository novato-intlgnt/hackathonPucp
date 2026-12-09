import { useLocale } from '../../i18n/LocaleProvider'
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
  const { t } = useLocale()
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    onSelect([Number(fields.get('lon')), Number(fields.get('lat'))])
  }
  return <form className="map-controls" onSubmit={submit}>
    <label>{t('weather.weatherMapPage.latitud')}<input name="lat" type="number" required min="-90" max="90" step="any" defaultValue={samplePoint[1]} /></label>
    <label>{t('weather.weatherMapPage.longitud')}<input name="lon" type="number" required min="-180" max="180" step="any" defaultValue={samplePoint[0]} /></label>
    <button className="button" type="submit">{t('weather.weatherMapPage.consultar')}</button>
  </form>
}

function PointResult({ forecast, validAt, point, fixture }: {
  forecast: Forecast; validAt: string; point?: LonLat; fixture?: string
}) {
  const { t } = useLocale()
  const query = useQuery(weatherQueries.point(point ? forecast.forecast_id : '', {
    coordinates: point ?? samplePoint, valid_at: validAt,
  }, fixture))
  const hour = query.data?.series.find((item) => item.valid_at === validAt)
  const cell = query.data?.cell
  const direction = hour?.values && windDirection(hour.values.U, hour.values.V)
  if (!point) return <p>{t('weather.weatherMapPage.seleccionaUnPuntoEnEl')}</p>
  return <>
    <p>Lat. {point[1].toFixed(5)}{' '}{t('weather.weatherMapPage.lon')}{' '}{point[0].toFixed(5)}</p>
    {query.isError ? <QueryError error={query.error} retry={() => void query.refetch()} />
      : query.isPending ? <p role="status">{t('weather.weatherMapPage.consultandoElPunto')}</p>
      : hour?.availability === 'available' && cell ? <>
        <p>{t('weather.weatherMapPage.celdaMasCercana')}{' '}{cell[1]}°, {cell[0]}° · {limaDate(validAt)}{' '}{t('weather.weatherMapPage.lima')}</p>
        <WeatherMetrics fields={hour.values} />
        <p>{direction == null ? t('weather.weatherMapPage.direccionDelVientoSinDato') : 'Viento desde ' + direction + '° respecto al norte.'}</p>
        <p>{forecast.source}{' '}{t('weather.weatherMapPage.conCoberturaElValorDe')}</p>
      </> : <Feedback title={hour?.availability === 'no_coverage' ? t('weather.weatherMapPage.sinCoberturaEnElPunto') : t('weather.weatherMapPage.celdaSinDatos')}
        detail={hour?.reason ?? t('weather.weatherMapPage.elServicioNoEntregoValores')} />}
  </>
}

type HistoricalGrid = { forecast: Forecast; validAt: string; grid: Grid }

function Viewer({ frames, fixture, copy }: {
  frames: ReturnType<typeof availableFrames>; fixture?: string; copy: (selection: HistoricalGrid) => void
}) {
  const { t } = useLocale()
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
    <Feedback title={t('weather.weatherMapPage.horaDelEnlaceNoDisponible')} detail={t('weather.weatherMapPage.esaSeleccionNoFiguraEn')} />
    <div><button className="button" onClick={() => choose(0)}>{t('weather.weatherMapPage.irALaPrimeraHora')}</button></div>
  </section>
  return <>
    <section className="surface map-panel" aria-label={t('weather.weatherMapPage.visorDeGrillaMeteorologica')}>
      <div className="map-controls map-toolbar">
        <label>{t('weather.weatherMapPage.horaValidaEnLima')}<select value={index} onChange={(event) => choose(Number(event.target.value))}>
          {frames.map(({ forecast: block, validAt: hour }, i) =>
            <option key={block.forecast_id + hour} value={i}>{limaDate(hour, true)} · {block.model ?? block.source}</option>)}
        </select></label>
        <div className="map-hour-buttons">
          <button className="button" disabled={index === 0} onClick={() => choose(index - 1)} aria-label={t('weather.weatherMapPage.anterior')} title={t('weather.weatherMapPage.anterior')}><ArrowLeft size={20} aria-hidden="true" /></button>
          <button className="button" disabled={index === frames.length - 1} onClick={() => choose(index + 1)} aria-label={t('weather.weatherMapPage.siguiente')} title={t('weather.weatherMapPage.siguiente')}><ArrowRight size={20} aria-hidden="true" /></button>
        </div>
        <label>{t('weather.weatherMapPage.capa')}<select value={variable} onChange={(event) => setVariable(event.target.value as WeatherLayer)}>
          {Object.entries(scales).map(([key, value]) => <option key={key} value={key}>{t(value.name)}</option>)}
        </select></label>
      </div>
      {forecast.mode === 'historical' && <p className="map-context">
        {forecast.model}{' '}{t('weather.weatherMapPage.insumoGfsOficial2024Grilla')}{' '}{forecast.grid.resolution_km} km
      </p>}
      {forecast.freshness === 'stale' && <p className="stale" role="status">{t('weather.weatherMapPage.pronosticoDesactualizado')}</p>}
      <GeoMap center={samplePoint} bounds={coverage} selected={point} onSelect={setPoint}>
        {data && <WeatherLayers grid={data} variable={variable} />}
      </GeoMap>
      {grid.isError && <QueryError error={grid.error} retry={() => void grid.refetch()} />}
      {grid.isPending && <p role="status">{t('weather.weatherMapPage.cargandoGrillaMeteorologica')}</p>}
      {data && <div className="map-legend">
        <h2>{t(scale.name)} ({scale.unit})</h2>
        <ul aria-label={t('weather.weatherMapPage.escalaYValoresFaltantes')}>
          {scale.colors.map((color, i) => <li key={color}><span style={{ background: color }} aria-hidden="true" />
            {i === 0 ? '< ' + scale.thresholds[0]
              : i === scale.thresholds.length ? '≥ ' + scale.thresholds[i - 1]
              : scale.thresholds[i - 1] + ' a < ' + scale.thresholds[i]}</li>)}
          <li><span style={{ background: missingColor }} aria-hidden="true" />{t('weather.weatherMapPage.sinDato')}</li>
        </ul>
        <p>{forecast.source} · <time dateTime={validAt}>{limaDate(validAt)}{' '}{t('weather.weatherMapPage.lima')}</time></p>
        <p>{data.shape.join(' × ')}{' '}{t('weather.weatherMapPage.celdas')}{' '}{forecast.grid.resolution_km == null ? t('weather.weatherMapPage.resolucionSinInformar') : 'Resolución ' + forecast.grid.resolution_km + ' km'} · {counts}{' '}{t('weather.weatherMapPage.de')}{' '}{data.shape[0] * data.shape[1]}{' '}{t('weather.weatherMapPage.conDato')}</p>
        {(!counts || data.reason) && <p role="status">{data.reason ?? t('weather.weatherMapPage.laCapaNoContieneDatos')}</p>}
        {coverage && (data.shape[0] < 2 || data.shape[1] < 2) && <p>{t('weather.weatherMapPage.laGrillaCareceDeEjes')}</p>}
        {!mocksEnabled && forecast.mode === 'historical' && <button type="button" className="button"
          onClick={() => copy({ forecast, validAt, grid: data })}>{t('weather.weatherMapPage.seleccionarEstaGrillaParaGuardar')}</button>}
      </div>}
    </section>
    <section className="surface map-panel" aria-labelledby="point-title">
      <h2 id="point-title">{t('weather.weatherMapPage.consultaPorPunto')}</h2>
      <PointForm onSelect={setPoint} />
      <div aria-live="polite"><PointResult forecast={forecast} validAt={validAt} point={point} fixture={fixture} /></div>
    </section>
    {forecast.warnings.length > 0 && <aside className="surface map-panel"><h2>{t('weather.weatherMapPage.advertencias')}</h2>
      <ul>{forecast.warnings.map((warning) => <li key={warning}>{warning}</li>)}</ul></aside>}
    <details className="surface map-panel">
      <summary>{t('weather.weatherMapPage.procedenciaYCobertura')}</summary>
      <dl className="map-provenance">
        <div><dt>{t('weather.weatherMapPage.dominio')}</dt><dd>{pilotDomain}</dd></div>
        <div><dt>{t('weather.weatherMapPage.modo')}</dt><dd>{{ live: 'En vivo', historical: 'Histórico', demo: 'Demostración' }[forecast.mode]}</dd></div>
        <div><dt>{t('weather.weatherMapPage.vigencia')}</dt><dd>{{ current: 'Vigente', stale: 'Desactualizado', historical: 'Histórico' }[forecast.freshness]}</dd></div>
        <div><dt>{t('weather.weatherMapPage.disponibilidadDelBloque')}</dt><dd>{t('weather.weatherMapPage.disponible')}</dd></div>
        <div><dt>{t('weather.weatherMapPage.fuenteYTipo')}</dt><dd>{forecast.source} · {forecast.field_source}</dd></div>
        <div><dt>{t('weather.weatherMapPage.modeloVersion')}</dt><dd>{forecast.model ?? t('weather.weatherMapPage.sinInformar')} / {forecast.version}</dd></div>
        <div><dt>{t('weather.weatherMapPage.snapshot')}</dt><dd>{forecast.snapshot_id ?? t('weather.weatherMapPage.sinInformar')}</dd></div>
        <div><dt>{t('weather.weatherMapPage.huellaDeInsumo')}</dt><dd>{forecast.input_hash ?? t('weather.weatherMapPage.sinInformar')}</dd></div>
        <div><dt>{t('weather.weatherMapPage.emision')}</dt><dd>{forecast.issued_at ? limaDate(forecast.issued_at) + ' · Lima' : t('weather.weatherMapPage.sinInformar')}</dd></div>
        <div><dt>{t('weather.weatherMapPage.adquisicion')}</dt><dd>{forecast.acquired_at ? limaDate(forecast.acquired_at) + ' · Lima' : t('weather.weatherMapPage.sinInformar')}</dd></div>
        <div><dt>{t('weather.weatherMapPage.grilla')}</dt><dd>{forecast.grid.id}</dd></div>
        <div><dt>{t('weather.weatherMapPage.limitesDeCentrosOS')}</dt><dd>{coverage?.map((value) => value.toFixed(5)).join(', ') ?? t('weather.weatherMapPage.sinCoberturaDeGrilla')}</dd></div>
      </dl>
    </details>
  </>
}

function SavedGrid({ copy }: { copy: HistoricalGrid }) {
  const { t } = useLocale()
  const [variable, setVariable] = useState<WeatherLayer>('T')
  const scale = scales[variable]
  return <>
    <p>{t('weather.weatherMapPage.grillaHistoricaDel')}{' '}{limaDate(copy.validAt)}{' '}{t('weather.weatherMapPage.lima2')}{' '}{copy.forecast.model} · {copy.forecast.source}.</p>
    <label>{t('weather.weatherMapPage.capa')}<select value={variable} onChange={(event) => setVariable(event.target.value as WeatherLayer)}>
      {Object.entries(scales).map(([key, value]) => <option key={key} value={key}>{t(value.name)}</option>)}
    </select></label>
    <GeoMap center={samplePoint} bounds={centerCoverage(copy.grid)} showTiles={false}>
      <WeatherLayers grid={copy.grid} variable={variable} />
    </GeoMap>
    <p>{t(scale.name)} ({scale.unit}) · {copy.grid.shape.join(' × ')}{' '}{t('weather.weatherMapPage.celdas2')}</p>
    <div className="map-legend"><ul aria-label={t('weather.weatherMapPage.escalaYValoresFaltantes')}>
      {scale.colors.map((color, index) => <li key={color}><span style={{ background: color }} aria-hidden="true" />
        {index === 0 ? '< ' + scale.thresholds[0]
          : index === scale.thresholds.length ? '≥ ' + scale.thresholds[index - 1]
            : scale.thresholds[index - 1] + ' a < ' + scale.thresholds[index]}</li>)}
      <li><span style={{ background: missingColor }} aria-hidden="true" />{t('weather.weatherMapPage.sinDato')}</li>
    </ul></div>
  </>
}

export default function WeatherMapPage() {
  const { t } = useLocale()
  const [selected, setSelected] = useState<HistoricalGrid>()
  const { catalog, fixture, mode } = useWeatherCatalog()
  const frames = availableFrames(catalog.data?.forecasts ?? [])
  const unavailable = catalog.data?.forecasts.filter((block) => block.coverage !== 'available') ?? []
  return <div className="weather-map">
    <div className="page-intro">
      <h1>{t('weather.weatherMapPage.mapaMeteorologico')}</h1>
      <p>{t('weather.weatherMapPage.cordilleraBlanca')}{' '}{{ live: 'En vivo', historical: 'Replay histórico', demo: 'Demostración' }[mode]}</p>
    </div>
    {mocksEnabled && <div className="simulation"><p><strong>{t('weather.weatherMapPage.datosSimulados')}</strong>{' '}{t('weather.weatherMapPage.soloParaProbarLaAplicacion')}</p>
      <Link to="/ajustes">{t('weather.weatherMapPage.verEscenarios')}</Link></div>}
    {catalog.isError ? <QueryError error={catalog.error} retry={() => void catalog.refetch()} />
      : catalog.isPending ? <p role="status">{t('weather.weatherMapPage.cargandoHorasDisponibles')}</p>
      : frames.length ? <Viewer key={fixture ?? mode} frames={frames} fixture={fixture} copy={setSelected} />
      : <Feedback title={t('weather.weatherMapPage.sinHorasDisponibles')} detail={t('weather.weatherMapPage.elCatalogoNoOfreceHoras')} />}
    {selected && <p>{t('weather.weatherMapPage.horaElegidaParaCopiar')}{' '}{limaDate(selected.validAt)}{' '}{t('weather.weatherMapPage.lima2')}</p>}
    {!mocksEnabled && <LocalCopy slot="weather:grid" value={selected}>
      {(copy) => <SavedGrid key={copy.forecast.forecast_id + copy.validAt} copy={copy} />}
    </LocalCopy>}
    {unavailable.length > 0 && <section className="surface map-panel"><h2>{t('weather.weatherMapPage.horasNoDisponibles')}</h2>
      <ul>{unavailable.map((block) => <li key={block.forecast_id}>{limaDate(block.valid_from)}{' '}{t('weather.weatherMapPage.lima3')}{' '}{block.unavailable_reason
        ?? (block.coverage === 'no_coverage' ? 'Sin cobertura' : 'Contexto insuficiente')}</li>)}</ul></section>}
  </div>
}
