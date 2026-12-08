import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { cp, mkdir, mkdtemp, readFile, writeFile } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { setTimeout as delay } from 'node:timers/promises'

const frontend = fileURLToPath(new URL('../', import.meta.url))
const output = resolve(frontend, '../../.local-runs/f05-offline')
const executable = process.env.F05_CHROME
const sync = process.env.F05_SYNC === '1'
const kbps = Number(process.env.F05_KBPS ?? 0)
if (!executable) throw new Error('Define F05_CHROME con la ruta de Chromium.')
await mkdir(output, { recursive: true })
const profile = await mkdtemp(join(output, 'profile-'))
const base = 'http://127.0.0.1:18351'
assert.equal(await fetch(base, { signal: AbortSignal.timeout(1000) }).then(() => true, () => false), false, 'El puerto de QA debe estar libre')
const fixture = kbps ? join(frontend, 'dist') : await mkdtemp(join(output, 'build-'))
if (!kbps) await cp(join(frontend, 'dist'), fixture, { recursive: true })
const preview = spawn(process.execPath, [join(frontend, 'node_modules/vite/bin/vite.js'), 'preview', '--port', '18351', '--strictPort', '--outDir', fixture], {
  cwd: frontend, stdio: 'inherit', windowsHide: true,
})
const startBrowser = () => spawn(executable, ['--headless', '--remote-debugging-port=0', '--no-first-run', '--disable-background-networking',
  '--user-data-dir=' + profile, 'about:blank'], { windowsHide: true, stdio: 'ignore' })
let browser = startBrowser()

async function until(check, description) {
  for (let attempt = 0; attempt < 800; attempt++) {
    try { if (await check()) return } catch (error) { if (attempt === 799) throw error }
    await delay(50)
  }
  throw new Error('Sin respuesta: ' + description)
}

let socket
async function connect() {
  let targets
  await until(async () => {
    const [debugPort] = (await readFile(join(profile, 'DevToolsActivePort'), 'utf8')).split('\n')
    targets = await (await fetch('http://127.0.0.1:' + debugPort + '/json/list')).json()
    return targets.some(({ type }) => type === 'page')
  }, 'Chromium')
  socket = new WebSocket(targets.find(({ type }) => type === 'page').webSocketDebuggerUrl)
  await new Promise((ok, fail) => {
    socket.addEventListener('open', ok, { once: true })
    socket.addEventListener('error', fail, { once: true })
  })
  let id = 0
  const pending = new Map()
  socket.onmessage = ({ data }) => {
    const message = JSON.parse(data)
    pending.get(message.id)?.(message)
    pending.delete(message.id)
  }
  return (method, params = {}) => new Promise((ok, fail) => {
    pending.set(++id, ({ result, error }) => error ? fail(new Error(error.message)) : ok(result))
    socket.send(JSON.stringify({ id, method, params }))
  })
}

try {
  await until(async () => {
    if (preview.exitCode !== null) throw new Error('Preview terminó')
    return (await fetch(base + '/pastoreo-worker.js')).ok
  }, 'preview')
  let send = await connect()
  const run = async (expression) => {
    const { result, exceptionDetails } = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text)
    return result.value
  }
  async function button(text) {
    await until(() => run(`(() => {
      const button = [...document.querySelectorAll('button')].find(b => !b.disabled && b.textContent === ${JSON.stringify(text)});
      if (!button) return false;
      button.click();
      return true;
    })()`), text)
  }
  const navigate = (path) => send('Page.navigate', { url: base + path })
  await send('Network.enable')
  if (kbps > 0) {
    await send('Network.emulateNetworkConditions', { offline: false, latency: 150,
      downloadThroughput: kbps * 125, uploadThroughput: kbps * 125 })
    await send('Emulation.setCPUThrottlingRate', { rate: 4 })
  }
  const saveShot = async (name) => {
    const { data } = await send('Page.captureScreenshot', { format: 'png' })
    await writeFile(join(profile, name + '.png'), Buffer.from(data, 'base64'))
  }
  let commit
  if (sync) {
    await navigate('/pastoreo-worker.js')
    await until(() => run('location.pathname === "/pastoreo-worker.js"'), 'origen de prueba')
    await run(`new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real', 1)
      opening.onupgradeneeded = () => {
        const drafts = opening.result.createObjectStore('drafts', { keyPath: 'slot' })
        for (const slot of ['weather:point:synthetic', 'weather:grid:synthetic', 'plan:synthetic'])
          drafts.add({ slot, schema: 1, value: { fixture: true }, date: '2026-12-08T00:00:00Z' })
      }
      opening.onerror = () => reject(opening.error)
      opening.onsuccess = () => { opening.result.close(); resolve() }
    })`)
  }
  const opened = performance.now()
  await navigate('/rebano/nuevo')
  await until(() => run('Boolean(navigator.serviceWorker.controller && document.querySelector("#herd-name"))'), 'preparación')
  console.log('Primera apertura y control del shell (ms):', Math.round(performance.now() - opened), { kbps })
  const manifest = await send('Page.getAppManifest')
  assert.equal(JSON.parse(manifest.data).name, 'Pastoreo Andino')
  await run(`const field = document.querySelector('#herd-name');
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(field, 'Rebaño sintético F05');
    field.dispatchEvent(new Event('input', { bubbles: true }));
    document.querySelector('form details').open = true`)
  const started = performance.now()
  await button('Guardar en este dispositivo')
  await until(() => run('document.body.innerText.includes("Borrador guardado en este dispositivo")'), 'guardado')
  console.log('Confirmación de guardado local (ms):', Math.round(performance.now() - started))
  if (sync) {
    const persisted = await run(`new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real', 2)
      opening.onerror = () => reject(opening.error)
      opening.onsuccess = () => {
        const db = opening.result
        const rows = db.transaction('drafts').objectStore('drafts').getAll()
        rows.onsuccess = () => { db.close(); resolve(rows.result.map(row => row.slot)) }
      }
    })`)
    assert.equal(persisted.length, 4)
    assert.equal(await run('navigator.serviceWorker.controller.scriptURL.endsWith("/pastoreo-worker.js")'), true)
    await run(`window.fetchBeforeLoss = fetch
      window.fetch = async (input, options) => {
        const response = await window.fetchBeforeLoss(input, options)
        if (options?.method === 'POST' && new URL(input, location.href).pathname.endsWith('/herds')) {
          window.committed = { status: response.status, body: options.body, result: await response.json() }
          throw new TypeError('Respuesta perdida en QA')
        }
        return response
      }`)
    await button('Guardar rebaño')
    await until(() => run('Boolean(window.committed && document.body.innerText.includes("Trabajo pendiente"))'), 'respuesta perdida')
    commit = await run('window.committed')
    assert.equal(commit.status, 201)
    await navigate('/ajustes')
    await until(() => run('document.body.innerText.includes("Resultado por confirmar")'), 'estado incierto')
    await saveShot('resultado-incierto')
  }
  if (!kbps) {
    const worker = join(fixture, 'pastoreo-worker.js')
    const current = await readFile(worker, 'utf8')
    const version = current.match(/^const VERSION = "([a-f0-9]+)";/)[1]
    await writeFile(worker, current.replace(version, version + '-qa'))
    await run('navigator.serviceWorker.getRegistration().then(registration => registration.update())')
    await until(() => run('navigator.serviceWorker.getRegistration().then(registration => !!registration.waiting)'), 'actualización pendiente')
    const keys = await run('caches.keys()')
    assert.ok(keys.includes('pastoreo-shell-' + version))
    assert.ok(keys.includes('pastoreo-shell-' + version + '-qa'))
    const closed = new Promise((ok) => browser.once('exit', ok))
    void send('Browser.close').catch(() => {})
    await closed
    socket.close()
    if (!sync) preview.kill()
    browser = startBrowser()
    send = await connect()
    await send('Network.enable')
    await navigate('/rebano/nuevo')
    await until(() => run('Boolean(navigator.serviceWorker.controller && document.querySelector("#herd-name"))'), 'reinicio sin preview')
    assert.deepEqual(await run('caches.keys()'), ['pastoreo-shell-' + version + '-qa'])
    await run('document.querySelector("form details").open = true')
    await button('Recuperar borrador')
    await until(() => run('document.querySelector("#herd-name")?.value === "Rebaño sintético F05"'), 'borrador tras actualización')
    console.log('Actualización en espera, reinicio sin preview y borrador preservado.')
    if (sync) {
      await navigate('/ajustes')
      await until(() => run('document.body.innerText.includes("Resultado por confirmar")'), 'operación tras reinicio')
      await saveShot('recuperacion')
      await run(`window.fetchBeforeRetry = fetch
        window.fetch = async (input, options) => {
          const response = await window.fetchBeforeRetry(input, options)
          if (options?.method === 'POST') window.repeated = { status: response.status, body: options.body }
          return response
        }`)
      await delay(2200)
      const started = performance.now()
      await button('Conciliar envío')
      await until(() => run('document.body.innerText.includes("Confirmada por el servicio")'), 'recibo recuperado')
      console.log('Conciliación después del reinicio (ms):', Math.round(performance.now() - started))
      assert.deepEqual(await run('window.repeated'), { status: 200, body: commit.body })
      const herd = await fetch(base + '/domain-api/v1/herds/' + commit.result.id).then(response => response.json())
      assert.equal(herd.version, commit.result.version)
      await saveShot('confirmacion')
      await navigate('/rebano/' + herd.id)
      const setField = (selector, value) => run(`(() => {
        const input = document.querySelector(${JSON.stringify(selector)})
        Object.getOwnPropertyDescriptor(Object.getPrototypeOf(input), 'value').set.call(input, ${JSON.stringify(value)})
        input.dispatchEvent(new Event('input', { bubbles: true }))
      })()`)
      await button('Registrar conteo')
      await setField('form input[inputmode=numeric]', '0')
      await setField('form input[type=datetime-local]', '2026-12-08T11:00')
      await run('document.querySelector("form").requestSubmit()')
      await until(() => run('document.body.innerText.includes("Registro guardado.")'), 'conteo absoluto')
      await button('Añadir observación')
      await setField('form textarea', 'Observación sintética F05.2')
      await setField('form input[type=datetime-local]', '2026-12-08T11:30')
      await run('document.querySelector("form").requestSubmit()')
      await until(() => run('document.body.innerText.includes("Registro guardado.")'), 'observación')
      await button('Registrar conteo')
      await setField('form input[inputmode=numeric]', '4')
      await setField('form input[type=datetime-local]', '2026-12-08T12:00')
      const edited = await fetch(base + '/domain-api/v1/herds/' + herd.id, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ operation_id: crypto.randomUUID(), base_version: herd.version + 1, changes: { name: 'Rebaño actualizado' } }),
      })
      assert.equal(edited.status, 200)
      await run('document.querySelector("form").requestSubmit()')
      await until(() => run('document.body.innerText.includes("Hay una modificación posterior")'), 'conflicto de conteo')
      await navigate('/ajustes')
      await button('Consultar rebaño vigente')
      await until(() => run('document.body.innerText.includes("Total enviado: 4. Total vigente: 0.")'), 'revisión del conteo')
      await run('document.querySelector("#trabajo-pendiente").scrollIntoView()')
      await saveShot('conflicto-y-revision')
      const history = await fetch(base + '/domain-api/v1/herds/' + herd.id + '/records').then(response => response.json())
      assert.deepEqual(history.records.map(row => row.kind).sort(), ['count', 'observation'])
    }
  }
  await send('Network.emulateNetworkConditions', { offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0 })
  if (sync) {
    await navigate('/rebano/nuevo')
    await until(() => run('Boolean(document.querySelector("#herd-name"))'), 'preparación offline')
    await run(`const input = document.querySelector('#herd-name')
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, 'Rebaño sintético offline')
      input.dispatchEvent(new Event('input', { bubbles: true }))`)
    await button('Guardar para enviar después')
    await until(() => run('document.body.innerText.includes("Trabajo pendiente")'), 'registro diferido')
    await saveShot('preparado-offline')
    await navigate('/ajustes')
    await until(() => run('document.body.innerText.includes("Pendiente de envío")'), 'trabajo pendiente offline')
    for (const [name, width, height] of [['movil', 390, 844], ['horizontal', 844, 390], ['tablet', 820, 1000]]) {
      await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: true })
      await run('document.querySelector("#trabajo-pendiente").scrollIntoView()')
      assert.equal(await run('document.documentElement.scrollWidth === innerWidth'), true)
      await saveShot('pendiente-' + name)
    }
    await run('document.documentElement.style.fontSize = "200%"')
    await saveShot('pendiente-texto-200')
    await send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 })
    await until(() => run('navigator.onLine'), 'conexión restablecida')
    assert.ok(await run('document.body.innerText.includes("Pendiente de envío")'))
    await button('Enviar registro')
    await until(() => run('[...document.querySelectorAll("a")].filter(a => a.textContent === "Abrir rebaño confirmado").length === 2'), 'confirmación diferida')
    await send('Network.emulateNetworkConditions', { offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0 })
  }
  const start = performance.now()
  await navigate('/rebano/nuevo')
  await until(() => run('document.querySelector("#herd-name")?.value === "" && !navigator.onLine'), 'ruta directa sin conexión')
  await run('document.querySelector("form details").open = true')
  await button('Recuperar borrador')
  await until(() => run('document.querySelector("#herd-name")?.value === "Rebaño sintético F05"'), 'recuperación')
  console.log('Apertura y recuperación offline (ms):', Math.round(performance.now() - start))
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
  await run('document.querySelector("form details").scrollIntoView({ block: "center" })')
  const { data } = await send('Page.captureScreenshot', { format: 'png' })
  await writeFile(join(output, 'borrador-recuperado.png'), Buffer.from(data, 'base64'))
  if (!kbps) {
    await send('Storage.overrideQuotaForOrigin', { origin: base, quotaSize: 1 })
    if (sync) await run(`(() => {
      const input = document.querySelector('#herd-name')
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, 'x'.repeat(100000))
      input.dispatchEvent(new Event('input', { bubbles: true }))
    })()`)
    await button('Reemplazar copia local')
    await until(() => run('document.body.innerText.includes("Falta espacio")'), 'cuota insuficiente')
    const quota = await send('Page.captureScreenshot', { format: 'png' })
    await writeFile(join(output, 'cuota-insuficiente.png'), Buffer.from(quota.data, 'base64'))
    await send('Storage.overrideQuotaForOrigin', { origin: base })
    await button('Recuperar borrador')
    assert.equal(await run('document.querySelector("#herd-name")?.value'), 'Rebaño sintético F05')
  }
  await button('Eliminar copia local')
  await until(() => run('document.body.innerText.includes("Copia local eliminada")'), 'eliminación')
  const cacheUrls = await run('(async () => (await (await caches.open((await caches.keys())[0])).keys()).map(r => new URL(r.url).pathname))()')
  assert.ok(cacheUrls.includes('/index.html'))
  assert.ok(cacheUrls.every((url) => !url.startsWith('/api') && !url.startsWith('/domain-api')))
  const shellBytes = await run(`(async () => {
    const cache = await caches.open((await caches.keys())[0]);
    const buffers = await Promise.all((await cache.keys()).map(async request => (await cache.match(request)).arrayBuffer()));
    return buffers.reduce((size, buffer) => size + buffer.byteLength, 0);
  })()`)
  console.log('Cuerpos de precaché sin comprimir (bytes):', shellBytes)
  await navigate('/planificador')
  await until(() => run('document.querySelector("h1")?.textContent === "Planificador"'), 'planificador offline')
  if (!kbps) {
    await button('Añadir alternativa')
    await run('document.querySelector("form details.local-storage").open = true')
    await button('Guardar en este dispositivo')
    await until(() => run('document.body.innerText.includes("Borrador guardado en este dispositivo")'), 'borrador de planificación')
    await navigate('/planificador')
    await until(() => run('document.querySelectorAll(".plan-alternative").length === 1'), 'formulario nuevo')
    await run('document.querySelector("form details.local-storage").open = true')
    await button('Recuperar borrador')
    await until(() => run('document.querySelectorAll(".plan-alternative").length === 2'), 'recuperar alternativas')
    await navigate('/rebano/pasturas')
    await button('Registrar pastura')
    await run(`const field = document.querySelector("form textarea");
      Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, "value").set.call(field, "-77.5, -9.5");
      field.dispatchEvent(new Event("input", { bubbles: true }));
      document.querySelector("form details.local-storage").open = true`)
    await button('Guardar en este dispositivo')
    await until(() => run('document.body.innerText.includes("Borrador guardado en este dispositivo")'), 'borrador territorial')
    await navigate('/rebano/pasturas')
    await button('Registrar pastura')
    await run('document.querySelector("form details.local-storage").open = true')
    await button('Recuperar borrador')
    await until(() => run('document.querySelector("form textarea")?.value === "-77.5, -9.5"'), 'recuperar coordenadas')
    await navigate('/ajustes')
    await button('Ver datos en este dispositivo')
    await until(() => run('document.body.innerText.includes("Borrador territorial")'), 'administrar copias')
    const settings = await send('Page.captureScreenshot', { format: 'png' })
    await writeFile(join(output, 'ajustes-offline.png'), Buffer.from(settings.data, 'base64'))
  }
  console.log('Chrome verificó manifest, caché pública, navegación offline y recuperación y borrado explícitos.')
} finally {
  socket?.close()
  browser.kill()
  preview.kill()
}
