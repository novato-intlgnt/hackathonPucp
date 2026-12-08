import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { ArrowUpRight, CalendarDays, CircleAlert, Clock3, Droplets, FlaskConical, Map, MapPin, Sprout, Thermometer, Wind } from 'lucide-react'
import { Link, useSearchParams } from 'react-router'
import { ApiError, mocksEnabled } from '../../api/http'
import { LocalCopy } from '../../app/local-drafts'
import type { Fields, Forecast, Mode } from '../../api/contracts'
import { samplePoint } from './fixtures-config'
import { displayMetrics, limaDate } from './presentation'
import { useWeatherCatalog, weatherQueries } from './queries'
import { availableFrames } from './map-data'

const modeLabel: Record<Mode, string> = {
  historical: 'Replay histórico', demo: 'Demostración', live: 'En vivo',
}
type HistoricalPoint = { forecast: Forecast; fields: Fields; coordinates: typeof samplePoint }
const actions = [
  { to: '/mapa', label: 'Ver mapa', detail: 'Zonas de pastoreo', icon: Map },
  { to: '/planificador', label: 'Planificar salida', detail: 'Horarios y recorridos', icon: CalendarDays },
  { to: '/rebano', label: 'Mi rebaño', detail: 'Perfiles y seguimiento', icon: Sprout },
]

export function Feedback({ title, detail, retry }: { title: string; detail: string; retry?: () => void }) {
  return <div className="feedback" role={retry ? 'alert' : 'status'}>
    <h3>{title}</h3>
    <p>{detail}</p>
    {retry && <button className="button mt-4" onClick={retry}>Volver a intentar</button>}
  </div>
}

export function QueryError({ error, retry }: { error: Error; retry: () => void }) {
  const title = error instanceof ApiError && error.kind === 'network' ? 'Conexión interrumpida'
    : error instanceof ApiError && error.kind === 'pending' ? 'Pronóstico en preparación' : 'No pudimos cargar el pronóstico'
  return <Feedback title={title} detail={error.message} retry={retry} />
}

export function WeatherMetrics({ fields }: { fields: Fields }) {
  const metrics = displayMetrics(fields)
  if (!metrics) return <Feedback title="Mediciones no disponibles" detail="El servicio devolvió valores incompletos o inválidos." />
  return <dl className="metrics">
    <div className="metric"><dt><Thermometer aria-hidden="true" size={18} /> Temperatura</dt>
      <dd>{metrics.temperature} <span>°C</span></dd></div>
    <div className="metric"><dt><Droplets aria-hidden="true" size={18} /> Humedad relativa</dt>
      <dd>{metrics.humidity} <span>%</span></dd></div>
    <div className="metric"><dt><Wind aria-hidden="true" size={18} /> Rapidez del viento</dt>
      <dd>{metrics.wind} <span>m/s</span></dd></div>
  </dl>
}

function ForecastDetails({ forecast, fixture, copy }: {
  forecast: Forecast; fixture?: string; copy: (value: HistoricalPoint | undefined) => void
}) {
  const point = useQuery(weatherQueries.point(forecast.forecast_id, {
    coordinates: samplePoint, valid_at: forecast.valid_from,
  }, fixture))
  const hour = point.data?.series.find((entry) => entry?.valid_at === forecast.valid_from)
  const fields = hour?.availability === 'available' ? hour.values : undefined
  return <>
    <div className="weather-meta">
      <span className="mode">{modeLabel[forecast.mode]}</span>
      <time dateTime={forecast.valid_from}><Clock3 size={16} aria-hidden="true" />{limaDate(forecast.valid_from)} · Lima</time>
    </div>
    {forecast.mode === 'historical' && <p>Predicción para la fecha indicada. Cada valor representa una celda de {forecast.grid.resolution_km} km.</p>}
    {forecast.freshness === 'stale' && <p className="stale" role="status"><CircleAlert size={18} aria-hidden="true" /> Pronóstico desactualizado</p>}
    {point.isError && <QueryError error={point.error} retry={() => void point.refetch()} />}
    {point.isPending && <Feedback title="Cargando mediciones…" detail="Consultando el pronóstico para el punto de referencia." />}
    {point.isSuccess && (hour?.availability === 'available' && hour.values
      ? <WeatherMetrics fields={hour.values} />
      : <Feedback title={hour?.availability === 'no_coverage' ? 'Sin cobertura'
        : hour?.availability === 'insufficient_context' ? 'Contexto temporal insuficiente' : 'Sin datos para esta hora'}
        detail={hour?.reason ?? 'El servicio no entregó mediciones para la hora consultada.'} />)}
    <dl className="provenance">
      <div><dt>Fuente</dt><dd>{forecast.source}</dd></div>
      <div><dt>Modelo</dt><dd>{forecast.model ?? 'Sin modelo de IA informado'}</dd></div>
    </dl>
    {!mocksEnabled && forecast.mode === 'historical' && fields &&
      <button type="button" className="button mt-4" onClick={() => copy({ forecast, fields, coordinates: samplePoint })}>Seleccionar esta hora para guardar</button>}
  </>
}

export function WeatherHome() {
  const [selected, setSelected] = useState<HistoricalPoint>()
  const { catalog, fixture } = useWeatherCatalog()
  const [params] = useSearchParams()
  const blocks = catalog.data?.forecasts ?? []
  const frame = availableFrames(blocks).find(({ forecast, validAt }) =>
    forecast.forecast_id === params.get('bloque') && validAt === params.get('hora'))
  const unavailableHour = !frame && (params.has('bloque') || params.has('hora'))
  const forecast = frame ? { ...frame.forecast, valid_from: frame.validAt } : blocks[0]

  return <>
    <div className="page-intro">
      <p className="place"><MapPin size={18} aria-hidden="true" /> Cordillera Blanca</p>
      <h1>Planifica tu pastoreo</h1>
      <p>Consulta el tiempo antes de elegir cuándo y por dónde salir con tu rebaño.</p>
    </div>
    {mocksEnabled && <div className="simulation">
      <FlaskConical size={21} aria-hidden="true" />
      <p><strong>Datos simulados.</strong> Solo para probar la aplicación.</p>
      <Link to="/ajustes">Ver escenarios</Link>
    </div>}
    <div className="dashboard-grid">
      <section className="weather" aria-labelledby="weather-title">
        <div className="weather-heading">
          <h2 id="weather-title">Tiempo en el punto de referencia</h2>
          <p>{samplePoint[1]}° lat. · {samplePoint[0]}° lon.</p>
        </div>
        <div className="weather-body">
          {catalog.isError && <QueryError error={catalog.error} retry={() => void catalog.refetch()} />}
          {catalog.isPending && <Feedback title="Buscando el pronóstico…" detail="Consultando los bloques disponibles." />}
          {catalog.isSuccess && (unavailableHour
            ? <Feedback title="Hora del enlace no disponible" detail="Abre el mapa y elige una hora del catálogo." />
            : forecast
            ? <ForecastDetails key={forecast.forecast_id} forecast={forecast} fixture={fixture} copy={setSelected} />
            : <Feedback title="Sin pronósticos disponibles" detail="El servicio todavía no tiene un bloque para este modo y dominio." />)}
          {selected && <p>Hora elegida para copiar: {limaDate(selected.forecast.valid_from)} · Lima.</p>}
          {!mocksEnabled && <LocalCopy slot="weather:reference" value={selected}>
            {({ forecast: historical, fields, coordinates }) => <>
              <p>Dato histórico válido el {limaDate(historical.valid_from)} · Lima.</p>
              <p>{historical.model} · {historical.source} · {coordinates.join(', ')}</p>
              <WeatherMetrics fields={fields} />
            </>}
          </LocalCopy>}
        </div>
      </section>
      <aside className="surface warnings" aria-labelledby="warnings-title">
        <CircleAlert size={23} aria-hidden="true" />
        <h2 id="warnings-title">Advertencias</h2>
        {forecast && catalog.isSuccess
          ? forecast.warnings?.length
            ? <ul>{forecast.warnings.map((warning) => <li key={warning}>{warning}</li>)}</ul>
            : <p>El bloque no incluye advertencias.</p>
          : <p>Advertencias sin consultar.</p>}
        <p className="warning-note">Revisa las condiciones del terreno antes de elegir tu recorrido.</p>
      </aside>
    </div>
    <section className="shortcuts" aria-labelledby="shortcuts-title">
      <h2 id="shortcuts-title">Prepara tu salida</h2>
      <div className="shortcut-grid">
        {actions.map(({ to, label, detail, icon: Icon }) => <Link className="surface shortcut" to={to === '/mapa' ? { pathname: to, search: params.toString() } : to} key={to}>
          <span className="action-icon"><Icon aria-hidden="true" size={23} /></span>
          <span><strong>{label}</strong><span className="action-detail">{detail}</span></span>
          <ArrowUpRight className="action-arrow" aria-hidden="true" size={19} />
        </Link>)}
      </div>
    </section>
  </>
}
