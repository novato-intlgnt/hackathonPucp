import assert from 'node:assert/strict'
import { preview } from 'vite'

const server = await preview({ configLoader: 'runner', preview: { host: '127.0.0.1', port: 0 } })
try {
  const address = server.httpServer.address()
  assert(address && typeof address !== 'string')
  for (const path of ['/mapa', '/rebano/nuevo', '/rebano/pasturas', '/rebano/recorridos', '/planificador', '/planificador/11111111-1111-4111-8111-111111111111']) {
    const reply = await fetch('http://127.0.0.1:' + address.port + path, { signal: AbortSignal.timeout(5000) })
    assert.equal(reply.status, 200)
    assert.match(await reply.text(), /<div id="root">/)
  }
  console.log('Preview: Mapa, rutas ganaderas y planes responden con el documento de la aplicación.')
} finally {
  await server.close()
}
