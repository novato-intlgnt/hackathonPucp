import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { spawn } from 'node:child_process'
import { mkdtemp } from 'node:fs/promises'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import { setTimeout as delay } from 'node:timers/promises'

const server = createServer((req, res) => res.writeHead(200, { 'Content-Type': 'text/html' }).end('<title>F05</title>'))
await new Promise(ok => server.listen(0, '127.0.0.1', ok))
const profile = await mkdtemp(join(tmpdir(), 'pastoreo-firefox-'))
const firefoxPath = process.env.F05_FIREFOX
if (!firefoxPath) throw Error('Define F05_FIREFOX con la ruta de Firefox.')
const firefox = spawn(firefoxPath, [
  ...(process.platform === 'win32' ? ['-wait-for-browser'] : []), '-headless', '-no-remote', '-profile', profile, '--remote-debugging-port', '18403', 'about:blank',
], { windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'] })
let ws
try {
  await Promise.race([
    new Promise((ok, fail) => {
      firefox.stderr.on('data', text => { if (String(text).includes('WebDriver BiDi listening')) ok() })
      firefox.on('exit', code => fail(Error('Firefox exited: ' + code)))
    }),
    delay(15000, undefined, { ref: false }).then(() => { throw Error('Firefox startup timeout') }),
  ])
  ws = new WebSocket('ws://127.0.0.1:18403/session')
  await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = fail })
  let seq = 0
  const send = (method, params = {}) => new Promise((ok, fail) => {
    const id = ++seq
    function receive({ data }) {
      const response = JSON.parse(data)
      if (response.id !== id) return
      ws.removeEventListener('message', receive)
      if (response.type === 'error') fail(Error(response.message))
      else ok(response.result)
    }
    ws.addEventListener('message', receive)
    ws.send(JSON.stringify({ id, method, params }))
  })
  const session = await send('session.new', { capabilities: {} })
  const a = (await send('browsingContext.getTree')).contexts[0].context
  const b = (await send('browsingContext.create', { type: 'tab' })).context
  const url = 'http://127.0.0.1:' + server.address().port
  for (const context of [a, b]) await send('browsingContext.navigate', { context, url, wait: 'complete' })
  const evaluate = async (context, expression) => {
    const result = await send('script.evaluate', { target: { context }, expression, awaitPromise: true })
    assert.equal(result.type, 'success', JSON.stringify(result))
    return result.result.value
  }
  assert.equal(await evaluate(a, 'isSecureContext && typeof navigator.geolocation.watchPosition === "function"'), true)
  assert.equal(await evaluate(a, 'new Promise(resolve => { navigator.locks.request("f05-test", () => new Promise(() => resolve(true))) })'), true)
  assert.equal(await evaluate(b, 'navigator.locks.request("f05-test", {ifAvailable:true}, lock => lock === null)'), true)
  assert.equal(await evaluate(b, `(async () => {
    const input = 'Pastoreo Andino';
    const stream = new Blob([input]).stream()
      .pipeThrough(new CompressionStream('gzip'))
      .pipeThrough(new DecompressionStream('gzip'));
    return await new Response(stream).text() === input;
  })()`), true)
  assert.equal(await evaluate(b, `new Promise((resolve, reject) => {
    const req = indexedDB.open('i04-firefox', 1);
    req.onupgradeneeded = () => req.result.createObjectStore('test');
    req.onerror = () => reject(req.error);
    req.onsuccess = () => {
      const db = req.result;
      const tx = db.transaction('test', 'readwrite');
      tx.objectStore('test').put('observed', 'id');
      tx.onabort = () => reject(tx.error);
      tx.oncomplete = () => {
        const get = db.transaction('test').objectStore('test').get('id');
        get.onsuccess = () => { db.close(); resolve(get.result === 'observed'); };
      };
    };
  })`), true)
  assert.equal(await evaluate(b, '"serviceWorker" in navigator'), true)
  await send('browsingContext.close', { context: a })
  assert.equal(await evaluate(b, 'navigator.locks.request("f05-test", lock => !!lock)'), true)
  console.log('Firefox', session.capabilities.browserVersion, 'Gzip, IndexedDB, API PWA, geolocalización y Web Locks: exclusión entre pestañas y liberación al cerrar.')
} finally {
  ws?.close()
  firefox.kill()
  server.close()
}
