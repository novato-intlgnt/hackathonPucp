import { createServer, request } from 'node:http'
import { once } from 'node:events'

// Loopback relay used only by QA. Faults terminate the browser connection.
export async function faultRelay(port) {
  let nextFault
  let dropped
  const relay = createServer((incoming, client) => {
    const observed = incoming.method === 'POST' && incoming.url === '/domain-api/v1/observed-routes'
    const fault = observed ? nextFault : undefined

    const host = '127.0.0.1:' + port
    const headers = { ...incoming.headers, host }
    if (headers.origin) headers.origin = 'http://' + host
    const upstream = request({ host: '127.0.0.1', port, path: incoming.url, method: incoming.method, headers }, reply => {
      if (fault === 'receipt' && [200, 201].includes(reply.statusCode)) {
        const chunks = []
        reply.on('data', chunk => chunks.push(chunk))
        reply.on('end', () => {
          dropped ??= JSON.parse(Buffer.concat(chunks))
          client.socket?.resetAndDestroy()
        })
        return
      }
      client.writeHead(reply.statusCode, reply.headers)
      reply.pipe(client)
    })
    upstream.on('error', () => client.socket?.resetAndDestroy())
    client.on('close', () => upstream.destroy())
    incoming.on('error', () => upstream.destroy())
    if (fault === 'upload') {
      incoming.once('data', chunk => {
        const partial = chunk.subarray(0, Math.max(1, Math.floor(chunk.length / 2)))
        upstream.write(partial, () => client.socket?.resetAndDestroy())
      })
    } else incoming.pipe(upstream)
  })
  relay.listen(0, '127.0.0.1')
  await once(relay, 'listening')
  return {
    base: 'http://127.0.0.1:' + relay.address().port,
    fault: mode => { nextFault = mode },
    receipt: () => dropped,
    close: () => { relay.close(); relay.closeAllConnections() },
  }
}
