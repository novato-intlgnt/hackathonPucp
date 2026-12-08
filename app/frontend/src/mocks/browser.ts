import { setupWorker } from 'msw/browser'
import { apiUrl, domainUrl } from '../api/http'
import { handlersFor } from './handlers'
import { demoHerds, herdHandlers } from './herds'
import { planningHandlers } from './planning'

export async function startMocks() {
  const origin = window.location.origin
  const api = apiUrl('/v1/', origin).href
  const domain = domainUrl('/v1/', origin).href
  const herds = new Map(demoHerds.map((herd) => [herd.id, herd]))
  const worker = setupWorker(...planningHandlers(origin, herds), ...handlersFor(origin), ...herdHandlers(origin, 350, herds))
  await worker.start({
    serviceWorker: { url: import.meta.env.BASE_URL + 'mockServiceWorker.js' },
    onUnhandledRequest(request, print) {
      if (request.url.startsWith(api) || request.url.startsWith(domain)) print.error()
    },
  })
}
