import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter } from 'react-router'
import { mocksEnabled } from '../api/http'
import { App } from './App'
import './styles.css'

const root = createRoot(document.getElementById('root')!)
const queries = new QueryClient({
  defaultOptions: { queries: { retry: false, staleTime: 60_000, networkMode: 'always' } },
})

async function mount() {
  if (mocksEnabled) {
    const { startMocks } = await import('../mocks/browser')
    await startMocks()
  }

  root.render(
    <StrictMode>
      <QueryClientProvider client={queries}>
        <BrowserRouter basename={import.meta.env.BASE_URL}>
          <App />
        </BrowserRouter>
      </QueryClientProvider>
    </StrictMode>,
  )

  if (import.meta.env.PROD && !mocksEnabled && 'serviceWorker' in navigator) {
    const manifest = document.createElement('link')
    manifest.rel = 'manifest'
    manifest.href = '/manifest.webmanifest'
    document.head.append(manifest)
    void navigator.serviceWorker.register('/pastoreo-worker.js', { updateViaCache: 'none' }).catch((error: unknown) => {
      console.warn('No se pudo preparar la apertura sin conexión.', error)
    })
  }
}

mount().catch(() => {
  root.render(
    <main className="startup">
      <h1>Pastoreo Andino</h1>
      <p role="alert">No se pudo iniciar la simulación. Abre la aplicación en localhost o HTTPS y vuelve a intentar.</p>
      <button className="button" onClick={() => window.location.reload()}>Volver a intentar</button>
    </main>,
  )
})
