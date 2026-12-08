import { setupWorker } from 'msw/browser'
import { apiUrl } from '../api/http'
import { handlersFor } from './handlers'

export async function startMocks() {
  const origin = window.location.origin
  const api = apiUrl('/v1/', origin).href
  const worker = setupWorker(...handlersFor(origin))
  await worker.start({
    serviceWorker: { url: import.meta.env.BASE_URL + 'mockServiceWorker.js' },
    onUnhandledRequest(request, print) {
      if (request.url.startsWith(api)) print.error()
    },
  })
}
