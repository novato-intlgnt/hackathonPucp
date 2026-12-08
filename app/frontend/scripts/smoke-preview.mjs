import assert from 'node:assert/strict'
import { preview } from 'vite'

const server = await preview({ configLoader: 'runner', preview: { host: '127.0.0.1', port: 0 } })
try {
  const address = server.httpServer.address()
  assert(address && typeof address !== 'string')
  const reply = await fetch('http://127.0.0.1:' + address.port + '/mapa', { signal: AbortSignal.timeout(5000) })
  assert.equal(reply.status, 200)
  assert.match(await reply.text(), /<div id="root">/)
  console.log('Preview: /mapa responde con el documento de la aplicación.')
} finally {
  await server.close()
}
