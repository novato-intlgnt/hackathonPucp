import { PendingWork } from './PendingWork'
import { lazy, Suspense, useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { Link, NavLink, Outlet, Route, Routes, useLocation } from 'react-router'
import { CalendarDays, House, Map, Mountain, Settings, Sprout, Wifi, WifiOff } from 'lucide-react'
import { mocksEnabled } from '../api/http'
import { WeatherHome } from '../features/weather/WeatherHome'
import { scenarios } from '../features/weather/fixtures-config'
import { LocalStorageSettings } from './local-drafts'

const WeatherMapPage = lazy(() => import('../features/weather/WeatherMapPage'))
const PlanningPage = lazy(() => import('../features/planning/PlanningPage'))
const HerdWorkspace = lazy(() => import('../features/herds/HerdWorkspace'))

const destinations = [
  { to: '/', text: 'Inicio', icon: House },
  { to: '/mapa', text: 'Mapa', icon: Map },
  { to: '/planificador', text: 'Planificador', icon: CalendarDays },
  { to: '/rebano', text: 'Mi rebaño', icon: Sprout },
  { to: '/ajustes', text: 'Ajustes', icon: Settings },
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
  const online = useSyncExternalStore(subscribeConnection, () => navigator.onLine)
  const Icon = online ? Wifi : WifiOff
  return <span role="status" className="connection" data-online={online}><Icon size={17} aria-hidden="true" />
    {online ? 'Red detectada' : 'Red no detectada'}
  </span>
}

function AppShell() {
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
    }}>Ir al contenido</a>
    <header className="brand-bar">
      <Link to="/" className="brand">
        <span className="brand-mark"><Mountain size={27} strokeWidth={1.8} aria-hidden="true" /></span>
        <span>Pastoreo<span className="brand-accent"> Andino</span></span>
      </Link>
      <div className="mobile-connection"><ConnectivityIndicator /></div>
    </header>
    <nav className="navigation" aria-label="Navegación principal">
      {destinations.map(({ to, text, icon: Icon }) => (
        <NavLink key={to} to={to === '/' || to === '/mapa' ? { pathname: to, search } : to} end={to === '/'} className="nav-link">
          <Icon size={21} aria-hidden="true" /><span>{text}</span>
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
  return <>
    <h1>{title}</h1>
    <section className="surface mt-6 p-6">
      <p>{description}</p>
      <Link className="button mt-5" to="/">Consultar el tiempo</Link>
    </section>
  </>
}

function Preferences() {
  const [offlineState, setOfflineState] = useState('')
  async function checkOffline() {
    try {
      const registration = await navigator.serviceWorker?.getRegistration()
      if (!registration || !registration.active?.scriptURL.endsWith('/pastoreo-worker.js')) {
        setOfflineState('Aún no se ha preparado la apertura sin conexión.')
        return
      }
      if (!registration.waiting && navigator.onLine) await registration.update()
      setOfflineState(registration.waiting
        ? 'Actualización disponible. Guarda los borradores, cierra todas las pestañas de Pastoreo Andino y vuelve a abrir la aplicación.'
        : 'Aplicación preparada para abrir sin conexión. Los servicios se comprueban al consultar datos.')
    } catch {
      setOfflineState('No se pudo consultar si hay actualizaciones. Vuelve a intentar cuando tengas conexión.')
    }
  }
  return <>
    <h1>Ajustes</h1>
    <section className="surface mt-6 p-6">
      <h2>Fuente de datos</h2>
      <p>{mocksEnabled ? 'Los escenarios de prueba usan valores simulados.' : 'Consultas al servicio meteorológico configurado.'}</p>
      {mocksEnabled && <ul className="scenario-links">
        {Object.entries(scenarios).map(([key, text]) => (
          <li key={key}><Link className="button" to={`/?escenario=${key}`}>{text}</Link> <Link className="button" to={`/mapa?escenario=${key}`}>Mapa<span className="sr-only"> · {text}</span></Link></li>
        ))}
      </ul>}
    </section>
    {!mocksEnabled && <section className="surface mt-6 p-6">
      <h2>Uso sin conexión</h2>
      {window.matchMedia('(display-mode: standalone)').matches && <p>Aplicación abierta en modo instalado.</p>}
      <button type="button" className="button mt-5" onClick={() => void checkOffline()}>Comprobar aplicación y actualizaciones</button>
      <p role="status">{offlineState}</p>
      <LocalStorageSettings />
    </section>}
    {!mocksEnabled && <PendingWork />}
  </>
}

export function App() {
  return <Routes>
    <Route element={<AppShell />}>
      <Route index element={<WeatherHome />} />
      <Route path="mapa" element={<Suspense fallback={<p role="status">Cargando visor…</p>}><WeatherMapPage /></Suspense>} />
      <Route path="planificador/*" element={<Suspense fallback={<p role="status">Cargando planificador…</p>}><PlanningPage /></Suspense>} />
      <Route path="rebano/*" element={<Suspense fallback={<p role="status">Cargando Mi rebaño…</p>}><HerdWorkspace /></Suspense>} />
      <Route path="ajustes" element={<Preferences />} />
      <Route path="*" element={<SectionPage title="Página no encontrada" description="Revisa la dirección o vuelve al inicio." />} />
    </Route>
  </Routes>
}
