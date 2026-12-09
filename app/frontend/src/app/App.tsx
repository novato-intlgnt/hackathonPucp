import { LocaleProvider, useLocale } from '../i18n/LocaleProvider'
import { preference } from '../i18n/runtime'
import { PendingWork } from './PendingWork'
import { lazy, Suspense, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { Link, NavLink, Outlet, Route, Routes, useLocation } from 'react-router'
import { CalendarDays, Globe, House, Map, Mountain, Settings, Sprout, Wifi, WifiOff } from 'lucide-react'
import { mocksEnabled } from '../api/http'
import { WeatherHome } from '../features/weather/WeatherHome'
import { scenarios } from '../features/weather/fixtures-config'
import { LocalStorageSettings } from './local-drafts'

const WeatherMapPage = lazy(() => import('../features/weather/WeatherMapPage'))
const PlanningPage = lazy(() => import('../features/planning/PlanningPage'))
const HerdWorkspace = lazy(() => import('../features/herds/HerdWorkspace'))

const destinations = [
  { to: '/', text: 'navigation.home' as const, icon: House },
  { to: '/mapa', text: 'navigation.map' as const, icon: Map },
  { to: '/planificador', text: 'navigation.planner' as const, icon: CalendarDays },
  { to: '/rebano', text: 'navigation.herd' as const, icon: Sprout },
  { to: '/ajustes', text: 'navigation.settings' as const, icon: Settings },
]

function subscribeConnection(notify: () => void) {
  window.addEventListener('online', notify)
  window.addEventListener('offline', notify)
  return () => {
    window.removeEventListener('online', notify)
    window.removeEventListener('offline', notify)
  }
}

function ConnectivityIndicator() {
  const { t } = useLocale()
  const online = useSyncExternalStore(subscribeConnection, () => navigator.onLine)
  const Icon = online ? Wifi : WifiOff
  return <span role="status" className="connection" data-online={online}><Icon size={17} aria-hidden="true" />
    {online ? t('common.connected') : t('common.disconnected')}
  </span>
}

function AppShell() {
  const { t } = useLocale()
  const { pathname, search, hash } = useLocation()
  const previousPath = useRef(pathname)
  const main = useRef<HTMLElement>(null)
  useEffect(() => {
    if (previousPath.current !== pathname) {
      previousPath.current = pathname
      const target = hash && document.getElementById(hash.slice(1))
      if (target instanceof HTMLElement && main.current?.contains(target)) {
        target.focus()
      } else {
        main.current?.focus()
        window.scrollTo(0, 0)
      }
    }
  }, [pathname, hash])

  return <div className="shell">
    <a href="#contenido" className="skip-link" onClick={(event) => {
      event.preventDefault()
      main.current?.focus()
    }}>{t('accessibility.skip')}</a>
    <header className="brand-bar">
      <Link to="/" className="brand">
        <span className="brand-mark"><Mountain size={27} strokeWidth={1.8} aria-hidden="true" /></span>
        <span>Pastoreo<span className="brand-accent"> Andino</span></span>
      </Link>
      <div className="mobile-connection"><ConnectivityIndicator /></div>
      <details className="language-disclosure">
        <summary className="button" aria-label={t('settings.language')}><Globe size={19} aria-hidden="true" /></summary>
        <div className="language-panel surface"><LanguageChoice id="quick-language" /></div>
      </details>
    </header>
    <nav className="navigation" aria-label={t('accessibility.navigation')}>
      {destinations.map(({ to, text, icon: Icon }) => (
        <NavLink key={to} to={to === '/' || to === '/mapa' ? { pathname: to, search } : to} end={to === '/'} className="nav-link">
          <Icon size={21} aria-hidden="true" /><span>{t(text)}</span>
        </NavLink>
      ))}
    </nav>
    <div className="workspace">
      <div className="desktop-connection"><ConnectivityIndicator /></div>
      <main ref={main} id="contenido" className="content" tabIndex={-1}><Outlet /></main>
    </div>
  </div>
}

function SectionPage({ title, description }: { title: string; description: string }) {
  const { t } = useLocale()
  return <>
    <h1>{title}</h1>
    <section className="surface mt-6 p-6">
      <p>{description}</p>
      <Link className="button mt-5" to="/">{t('common.weatherLink')}</Link>
    </section>
  </>
}

function LanguageChoice({ id }: { id: string }) {
  const { t, locale, setLocale } = useLocale()
  return <>
    <label htmlFor={id}>{t('settings.language')}</label>
    <select id={id} className="block mt-2 max-w-full min-h-11 text-base" value={locale}
      onChange={event => setLocale(preference(event.target.value, mocksEnabled))} aria-describedby={id + '-status'}>
      <option value="es-PE">{t('settings.spanish')}</option>
      <option value="quz-PE">{t('settings.collao')}</option>
      {mocksEnabled && <option value="es-XA">{t('settings.pseudo')}</option>}
    </select>
    <p id={id + '-status'} role="status">{locale === 'quz-PE' && t('settings.collaoFallback')}</p>
  </>
}

function Preferences() {
  const { t } = useLocale()
  const [offlineState, setOfflineState] = useState<'offline.unprepared' | 'offline.update' | 'offline.ready' | 'offline.error'>()
  async function checkOffline() {
    try {
      const registration = await navigator.serviceWorker?.getRegistration()
      if (!registration || !registration.active?.scriptURL.endsWith('/pastoreo-worker.js')) {
        setOfflineState('offline.unprepared')
        return
      }
      if (!registration.waiting && navigator.onLine) await registration.update()
      setOfflineState(registration.waiting
        ? 'offline.update'
        : 'offline.ready')
    } catch {
      setOfflineState('offline.error')
    }
  }
  return <>
    <h1>{t('navigation.settings')}</h1>
    <section className="surface mt-6 p-6"><LanguageChoice id="interface-language" /></section>
    <section className="surface mt-6 p-6">
      <h2>{t('settings.data')}</h2>
      <p>{mocksEnabled ? t('settings.demoData') : t('settings.realData')}</p>
      {mocksEnabled && <ul className="scenario-links">
        {Object.entries(scenarios).map(([key, text]) => (
          <li key={key}><Link className="button" to={`/?escenario=${key}`}>{t(text)}</Link> <Link className="button" to={`/mapa?escenario=${key}`}>{t('navigation.map')}<span className="sr-only"> · {t(text)}</span></Link></li>
        ))}
      </ul>}
    </section>
    {!mocksEnabled && <section className="surface mt-6 p-6">
      <h2>{t('offline.heading')}</h2>
      {window.matchMedia('(display-mode: standalone)').matches && <p>{t('offline.installed')}</p>}
      <button type="button" className="button mt-5" onClick={() => void checkOffline()}>{t('offline.check')}</button>
      <p role="status">{offlineState && t(offlineState)}</p>
      <LocalStorageSettings />
    </section>}
    {!mocksEnabled && <PendingWork />}
  </>
}

function LocalizedRoutes() {
  const { t } = useLocale()
  return <Routes>
    <Route element={<AppShell />}>
      <Route index element={<WeatherHome />} />
      <Route path="mapa" element={<Suspense fallback={<p role="status">{t('map.loading')}</p>}><WeatherMapPage /></Suspense>} />
      <Route path="planificador/*" element={<Suspense fallback={<p role="status">{t('planning.loading')}</p>}><PlanningPage /></Suspense>} />
      <Route path="rebano/*" element={<Suspense fallback={<p role="status">{t('livestock.loading')}</p>}><HerdWorkspace /></Suspense>} />
      <Route path="ajustes" element={<Preferences />} />
      <Route path="*" element={<SectionPage title={t('errors.notFound')} description={t('errors.notFoundHelp')} />} />
    </Route>
  </Routes>
}

export function App() {
  return <LocaleProvider><LocalizedRoutes /></LocaleProvider>
}
