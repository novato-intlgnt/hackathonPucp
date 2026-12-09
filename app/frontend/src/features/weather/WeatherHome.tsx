import { errorText } from '../../i18n/runtime'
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
import { useLocale } from '../../i18n/LocaleProvider'
import type { Message } from '../../i18n/runtime'

const modeLabel = {
  historical: 'weather.modeHistorical', demo: 'weather.modeDemo', live: 'weather.modeLive',
} as const satisfies Record<Mode, Message>
type HistoricalPoint = { forecast: Forecast; fields: Fields; coordinates: typeof samplePoint }
const actions = [
  { to: '/mapa', label: 'weather.openMap', detail: 'weather.grazingAreas', icon: Map },
  { to: '/planificador', label: 'weather.planTrip', detail: 'weather.routes', icon: CalendarDays },
  { to: '/rebano', label: 'navigation.herd', detail: 'weather.herdProfiles', icon: Sprout },
] as const

export function Feedback({ title, detail, retry }: { title: string; detail: string; retry?: () => void }) {
  const { t } = useLocale()
  return <div className="feedback" role={retry ? 'alert' : 'status'}>
    <h3>{title}</h3>
    <p>{detail}</p>
    {retry && <button className="button mt-4" onClick={retry}>{t('weather.retry')}</button>}
  </div>
}

export function QueryError({ error, retry }: { error: Error; retry: () => void }) {
  const { t } = useLocale()
  const title = t(error instanceof ApiError && error.kind === 'network' ? 'weather.interrupted'
    : error instanceof ApiError && error.kind === 'pending' ? 'weather.pending' : 'weather.loadError')
  return <Feedback title={title} detail={errorText(error, t)} retry={retry} />
}

export function WeatherMetrics({ fields }: { fields: Fields }) {
  const { t } = useLocale()
  const metrics = displayMetrics(fields)
  if (!metrics) return <Feedback title={t('weather.invalidMeasurements')} detail={t('weather.invalidMeasurementsDetail')} />
  return <dl className="metrics">
    <div className="metric"><dt><Thermometer aria-hidden="true" size={18} /> {t('weather.temperature')}</dt>
      <dd>{metrics.temperature} <span>°C</span></dd></div>
    <div className="metric"><dt><Droplets aria-hidden="true" size={18} /> {t('weather.humidity')}</dt>
      <dd>{metrics.humidity} <span>%</span></dd></div>
    <div className="metric"><dt><Wind aria-hidden="true" size={18} /> {t('weather.windSpeed')}</dt>
      <dd>{metrics.wind} <span>m/s</span></dd></div>
  </dl>
}

function ForecastDetails({ forecast, fixture, copy }: {
  forecast: Forecast; fixture?: string; copy: (value: HistoricalPoint | undefined) => void
}) {
  const { t } = useLocale()
  const point = useQuery(weatherQueries.point(forecast.forecast_id, {
    coordinates: samplePoint, valid_at: forecast.valid_from,
  }, fixture))
  const hour = point.data?.series.find((entry) => entry?.valid_at === forecast.valid_from)
  const fields = hour?.availability === 'available' ? hour.values : undefined
  return <>
    <div className="weather-meta">
      <span className="mode">{t(modeLabel[forecast.mode])}</span>
      <time dateTime={forecast.valid_from}><Clock3 size={16} aria-hidden="true" />{limaDate(forecast.valid_from)}{' '}{t('weather.weatherHome.lima')}</time>
    </div>
    {forecast.mode === 'historical' && <p>{t('weather.historicalDetail', { resolution: forecast.grid.resolution_km })}</p>}
    {forecast.freshness === 'stale' && <p className="stale" role="status"><CircleAlert size={18} aria-hidden="true" /> {t('weather.stale')}</p>}
    {point.isError && <QueryError error={point.error} retry={() => void point.refetch()} />}
    {point.isPending && <Feedback title={t('weather.loadingMeasurements')} detail={t('weather.loadingMeasurementsDetail')} />}
    {point.isSuccess && (hour?.availability === 'available' && hour.values
      ? <WeatherMetrics fields={hour.values} />
      : <Feedback title={t(hour?.availability === 'no_coverage' ? 'weather.noCoverage'
        : hour?.availability === 'insufficient_context' ? 'weather.insufficientContext' : 'weather.noHourData')}
        detail={hour?.reason ?? t('weather.noHourDataDetail')} />)}
    <dl className="provenance">
      <div><dt>{t('weather.source')}</dt><dd>{forecast.source}</dd></div>
      <div><dt>{t('weather.model')}</dt><dd>{forecast.model ?? t('weather.noModel')}</dd></div>
    </dl>
    {!mocksEnabled && forecast.mode === 'historical' && fields &&
      <button type="button" className="button mt-4" onClick={() => copy({ forecast, fields, coordinates: samplePoint })}>{t('weather.selectHour')}</button>}
  </>
}

export function WeatherHome() {
  const { t } = useLocale()
  const [selected, setSelected] = useState<HistoricalPoint>()
  const { catalog, fixture } = useWeatherCatalog()
  const [params] = useSearchParams()
  const blocks = catalog.data?.forecasts ?? []
  const frame = availableFrames(blocks).find(({ forecast, validAt }) =>
    forecast.forecast_id === params.get('bloque') && validAt === params.get('hora'))
  const unavailableHour = !frame && (params.has('bloque') || params.has('hora'))
  const forecast = frame ? { ...frame.forecast, valid_from: frame.validAt } : blocks[0]

  return <>
    <div className="home-intro">
      <div className="page-intro">
        <p className="place"><MapPin size={18} aria-hidden="true" /> Cordillera Blanca</p>
        <h1>{t('brand.tagline')}</h1>
        <p>{t('weather.homeIntro')}</p>
      </div>
      <img src="/michiqnan/kusi-reposo.svg" alt="" width={420} height={380} />
    </div>
    {mocksEnabled && <div className="simulation">
      <FlaskConical size={21} aria-hidden="true" />
      <p><strong>{t('weather.simulatedData')}</strong> {t('weather.simulatedDetail')}</p>
      <Link to="/ajustes">{t('weather.viewScenarios')}</Link>
    </div>}
    <div className="dashboard-grid">
      <section className="weather" aria-labelledby="weather-title">
        <div className="weather-heading">
          <h2 id="weather-title">{t('weather.referenceHeading')}</h2>
          <p>{t('weather.referenceCoordinates', { latitude: samplePoint[1], longitude: samplePoint[0] })}</p>
        </div>
        <div className="weather-body">
          {catalog.isError && <QueryError error={catalog.error} retry={() => void catalog.refetch()} />}
          {catalog.isPending && <Feedback title={t('weather.searching')} detail={t('weather.searchingDetail')} />}
          {catalog.isSuccess && (unavailableHour
            ? <Feedback title={t('weather.unavailableLink')} detail={t('weather.unavailableLinkDetail')} />
            : forecast
            ? <ForecastDetails key={forecast.forecast_id} forecast={forecast} fixture={fixture} copy={setSelected} />
            : <div className="weather-empty">
              <img src="/michiqnan/kusi-sin-informacion.svg" alt="" width={420} height={380} />
              <Feedback title={t('weather.noForecasts')} detail={t('weather.noForecastsDetail')} />
            </div>)}
          {selected && <p>{t('weather.selectedHour', { date: limaDate(selected.forecast.valid_from) })}</p>}
          {!mocksEnabled && <LocalCopy slot="weather:reference" value={selected}>
            {({ forecast: historical, fields, coordinates }) => <>
              <p>{t('weather.validHistorical', { date: limaDate(historical.valid_from) })}</p>
              <p>{historical.model} · {historical.source} · {coordinates.join(', ')}</p>
              <WeatherMetrics fields={fields} />
            </>}
          </LocalCopy>}
        </div>
      </section>
      <aside className="surface warnings" aria-labelledby="warnings-title">
        <CircleAlert size={23} aria-hidden="true" />
        <h2 id="warnings-title">{t('weather.warnings')}</h2>
        {forecast && catalog.isSuccess
          ? forecast.warnings?.length
            ? <ul>{forecast.warnings.map((warning) => <li key={warning}>{warning}</li>)}</ul>
            : <p>{t('weather.noWarnings')}</p>
          : <p>{t('weather.warningsUnchecked')}</p>}
        <p className="warning-note">{t('weather.checkTerrain')}</p>
      </aside>
    </div>
    <section className="shortcuts" aria-labelledby="shortcuts-title">
      <h2 id="shortcuts-title">{t('weather.shortcuts')}</h2>
      <div className="shortcut-grid">
        {actions.map(({ to, label, detail, icon: Icon }) => <Link className="surface shortcut" to={to === '/mapa' ? { pathname: to, search: params.toString() } : to} key={to}>
          <span className="action-icon"><Icon aria-hidden="true" size={23} /></span>
          <span><strong>{t(label)}</strong><span className="action-detail">{t(detail)}</span></span>
          <ArrowUpRight className="action-arrow" aria-hidden="true" size={19} />
        </Link>)}
      </div>
    </section>
  </>
}
