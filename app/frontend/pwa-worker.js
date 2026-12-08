const PREFIX = 'pastoreo-shell-'
const CACHE = PREFIX + VERSION

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE)
    try {
      await cache.addAll(ASSETS.map((url) => new Request(url, { cache: 'reload', redirect: 'error' })))
    } catch (error) {
      await caches.delete(CACHE)
      throw error
    }
  })())
})

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys()
    await Promise.all(keys.filter((key) => key.startsWith(PREFIX) && key !== CACHE).map((key) => caches.delete(key)))
    await self.clients.claim()
  })())
})

self.addEventListener('fetch', (event) => {
  const { request } = event
  const url = new URL(request.url)
  if (request.method !== 'GET' || url.origin !== self.location.origin) return
  const navigation = request.mode === 'navigate'
    && /^\/(?:$|ajustes\/?$|mapa\/?$|planificador(?:\/|$)|rebano(?:\/|$))/.test(url.pathname)
  if (!navigation && (url.search || !ASSETS.includes(url.pathname))) return
  event.respondWith((async () => {
    const cache = await caches.open(CACHE)
    return await cache.match(navigation ? '/index.html' : request) ?? fetch(request)
  })())
})
