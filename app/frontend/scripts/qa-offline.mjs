import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { cp, mkdir, mkdtemp, readFile, unlink, writeFile } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { setTimeout as delay } from 'node:timers/promises'
import { faultRelay } from './qa-i04-faults.mjs'
import { verifyGeofence } from './qa-geofence.mjs'
import { verifyMobility } from './qa-mobility.mjs'

const frontend = fileURLToPath(new URL('../', import.meta.url))
const output = resolve(frontend, '../../.local-runs/f05-offline')
const executable = process.env.F05_CHROME
const sync = process.env.F05_SYNC === '1'
const mobility = process.env.F05_GPS === '1'
const pseudo = process.env.F055_DEMO_BUILD
const kbps = Number(process.env.F05_KBPS ?? 0)
if (!executable) throw new Error('Define F05_CHROME con la ruta de Chromium.')
await mkdir(output, { recursive: true })
const profile = await mkdtemp(join(output, 'profile-'))
const terrain = process.env.F05_TERRAIN === '1'
const geofence = process.env.F054_GEOFENCE === '1'
const port = pseudo ? String(18450 + [0, 128, 512, 2000].indexOf(kbps))
  : terrain ? String(18356 + [0, 128, 512, 2000].indexOf(kbps)) : '18351'
const previewBase = 'http://127.0.0.1:' + port
assert.equal(await fetch(previewBase, { signal: AbortSignal.timeout(1000) }).then(() => true, () => false), false, 'El puerto de QA debe estar libre')
const fixture = pseudo ? resolve(pseudo) : kbps ? join(frontend, 'dist') : await mkdtemp(join(output, 'build-'))
if (!kbps && !pseudo) await cp(join(frontend, 'dist'), fixture, { recursive: true })
if (mobility && !kbps) await cp(join(frontend, 'scripts/fixtures/terrain-lab.html'), join(fixture, 'terrain-lab.html'))
const preview = spawn(process.execPath, [join(frontend, 'node_modules/vite/bin/vite.js'), 'preview', '--port', port, '--strictPort', '--outDir', fixture], {
  cwd: frontend, stdio: 'inherit', windowsHide: true,
})
const relay = (geofence || process.env.I04_OBSERVED === '1') ? await faultRelay(Number(port)) : undefined
const base = relay?.base ?? previewBase
const startBrowser = () => spawn(executable, ['--headless', '--remote-debugging-port=0', '--no-first-run', '--disable-background-networking', ...((terrain || geofence || process.env.I04_OBSERVED) ? ['--enable-unsafe-swiftshader'] : []),
  '--user-data-dir=' + profile, 'about:blank'], { windowsHide: true, stdio: 'ignore' })
let browser = startBrowser()

async function until(check, description) {
  for (let attempt = 0; attempt < (terrain ? 3600 : 800); attempt++) {
    try { if (await check()) return } catch (error) { if (attempt === (terrain ? 3599 : 799)) throw error }
    await delay(50)
  }
  throw new Error('Sin respuesta: ' + description)
}

let domain
async function restartObservedDomain() {
  if (!process.env.I04_PYTHON) return
  if (domain) {
    const exited = new Promise(ok => domain.once('exit', ok))
    domain.kill()
    await exited
  } else {
    const occupied = await fetch('http://127.0.0.1:8001/api/v1/herds').then(() => true, () => false)
    assert.equal(occupied, false, 'El puerto de dominio debe estar libre')
  }
  domain = spawn(process.env.I04_PYTHON, ['-m', 'app.herd_api', '--port', '8001',
    '--database', join(profile, 'domain.sqlite3'), '--replay', process.env.PASTOREO_REPLAY], {
    cwd: resolve(frontend, '../..'), stdio: 'inherit', windowsHide: true,
  })
  await until(async () => domain.exitCode === null && (await fetch('http://127.0.0.1:8001/api/v1/herds')).ok, 'backend de dominio')
}

let socket
async function connect(targetId) {
  let targets
  const match = ({ type, id }) => type === 'page' && (!targetId || id === targetId)
  await until(async () => {
    const [debugPort] = (await readFile(join(profile, 'DevToolsActivePort'), 'utf8')).split('\n')
    targets = await (await fetch('http://127.0.0.1:' + debugPort + '/json/list')).json()
    return targets.some(match)
  }, 'Chromium')
  const channel = new WebSocket(targets.find(match).webSocketDebuggerUrl)
  if (!targetId) socket = channel
  await new Promise((ok, fail) => {
    channel.addEventListener('open', ok, { once: true })
    channel.addEventListener('error', fail, { once: true })
  })
  let id = 0
  const pending = new Map()
  channel.onmessage = ({ data }) => {
    const message = JSON.parse(data)
    pending.get(message.id)?.(message)
    pending.delete(message.id)
  }
  return (method, params = {}) => new Promise((ok, fail) => {
    pending.set(++id, ({ result, error }) => error ? fail(new Error(error.message)) : ok(result))
    channel.send(JSON.stringify({ id, method, params }))
  })
}

try {
  if (relay) await restartObservedDomain()
  await until(async () => {
    if (preview.exitCode !== null) throw new Error('Preview terminó')
    return (await fetch(base + (pseudo ? '/' : '/pastoreo-worker.js'))).ok
  }, 'preview')
  let send = await connect()
  const run = async (expression, target = send) => {
    const { result, exceptionDetails } = await target('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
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
  async function keepStateChangingLanguage(probe) {
    const before = await run(probe)
    await run('document.querySelector(".language-disclosure").open = true')
    for (const locale of ['quz-PE', 'es-PE']) {
      await run(`(() => {
        const select = document.querySelector('#quick-language')
        select.value = '${locale}'
        select.dispatchEvent(new Event('change', { bubbles: true }))
      })()`)
      await until(() => run(`Boolean(document.querySelector("#quick-language-status").textContent) === ${locale === 'quz-PE'}`), locale)
      assert.deepEqual(await run(probe), before, 'El cambio de idioma conserva el estado actual')
    }
    await run('document.querySelector(".language-disclosure").open = false')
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
  async function restartBrowser(suffix) {
    const worker = join(fixture, 'pastoreo-worker.js')
    const source = await readFile(worker, 'utf8')
    const current = source.match(/^const VERSION = "([^"]+)";/)[1]
    await writeFile(worker, source.replace(current, current + suffix))
    await run('navigator.serviceWorker.getRegistration().then(registration => registration.update())')
    await until(() => run('navigator.serviceWorker.getRegistration().then(registration => !!registration.waiting)'), 'actualización con recorrido pendiente')
    const closed = new Promise(ok => browser.once('exit', ok))
    void send('Browser.close').catch(() => {})
    await closed
    socket.close()
    await unlink(join(profile, 'DevToolsActivePort'))
    browser = startBrowser()
    send = await connect()
    await send('Network.enable')
    return send
  }

  if (pseudo) {
    await send('Performance.enable')
    const metrics = async () => Object.fromEntries((await send('Performance.getMetrics')).metrics
      .map(({ name, value }) => [name, value]))
    const boot = performance.now()
    await navigate('/ajustes')
    await until(() => run('Boolean(document.querySelector("#interface-language option[value=es-XA]"))'), 'selector demo')
    const startupMs = Math.round(performance.now() - boot)
    const changes = []
    for (const locale of ['es-XA', 'es-PE', 'es-XA', 'es-PE', 'es-XA']) {
      const before = await metrics()
      const start = performance.now()
      await run(`(() => {
        const select = document.querySelector('#interface-language')
        select.focus()
        select.value = ${JSON.stringify(locale)}
        select.dispatchEvent(new Event('change', { bubbles: true }))
      })()`)
      await until(() => run(`document.querySelector('h1').textContent.startsWith('［') === ${locale === 'es-XA'}`), locale)
      assert.equal(await run('document.activeElement.id'), 'interface-language')
      const elapsedMs = Math.round(performance.now() - start)
      const after = await metrics()
      changes.push({ locale, elapsedMs, layoutMs: Math.round((after.LayoutDuration - before.LayoutDuration) * 1000),
        scriptMs: Math.round((after.ScriptDuration - before.ScriptDuration) * 1000), heapBytes: after.JSHeapUsedSize })
    }
    console.log(JSON.stringify({ profile, kbps, startupMs, changes }))
    if (!kbps) {
      const layouts = []
      for (const route of ['/', '/mapa', '/planificador', '/rebano', '/rebano/pasturas', '/rebano/recorridos', '/ajustes']) {
        await navigate(route)
        await until(() => run("document.querySelector('h1')?.textContent.includes('［')"), route)
        assert.equal(await run('document.documentElement.lang'), 'es-PE')
        for (const [width, height] of [[390, 844], [844, 390], [768, 1024]]) {
          await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: true })
          for (const scale of [100, 125, 200]) {
            await run(`document.documentElement.style.fontSize = '${scale}%'`)
            const overflow = await run('Math.max(0, document.documentElement.scrollWidth - innerWidth)')
            if (overflow) layouts.push({ route, width, height, scale, overflow })
          }
        }
        if (route === '/' || route === '/mapa') {
          await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
          await saveShot(route === '/' ? 'f055-pseudo-home' : 'f055-pseudo-map')
          if (route === '/') {
            await run('document.querySelector(".language-disclosure").open = true')
            assert.equal(await run('document.documentElement.scrollWidth <= innerWidth'), true)
            await saveShot('f055-pseudo-language')
          }
        }
      }
      await navigate('/mapa')
      await until(() => run('document.querySelector(".leaflet-control-zoom-in")?.title.startsWith("［")'), 'zoom localizado')
      await until(() => run(`[...document.querySelectorAll('option')].some(option => option.value === 'RH' && option.textContent.startsWith('［'))`), 'opciones de capas localizadas')
      assert.equal(await run(`document.querySelector('.leaflet-control-zoom-in').getAttribute('aria-label').startsWith('［')`), true)
      await run('void (window.f055Map = document.querySelector(".leaflet-container"))')
      const { targetId } = await send('Target.createTarget', { url: base + '/ajustes', background: true })
      const tab = await connect(targetId)
      await until(() => run('document.querySelector("#interface-language")?.value === "es-XA"', tab), 'preferencia demo entre pestañas')
      await run(`const select = document.querySelector('#interface-language')
        select.value = 'es-PE'
        select.dispatchEvent(new Event('change', { bubbles: true }))`, tab)
      await until(() => run('document.querySelector(".leaflet-control-zoom-in")?.title === "Acercar"'), 'zoom tras cambio de idioma')
      await until(() => run(`[...document.querySelectorAll('option')].some(option => option.value === 'RH' && option.textContent === 'Humedad relativa')`), 'opciones de capas tras cambio de idioma')
      assert.equal(await run('window.f055Map === document.querySelector(".leaflet-container")'), true, 'Leaflet conserva su instancia')
      await send('Target.closeTarget', { targetId })
      console.log(JSON.stringify({ layouts, leafletPreserved: true }))
      assert.deepEqual(layouts, [], 'La expansión excede el ancho visible')
    }
  } else if (geofence) {
    await verifyGeofence({ send, run, navigate, button, until, saveShot, connect, base, restartBrowser })
    console.log(profile)
  } else if (terrain) {
    const width = kbps ? 390 : 1280
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: Boolean(kbps) })
    await navigate('/rebano/pasturas')
    await button('Registrar pastura')
    await run(`(() => {
      for (const [selector, value] of [
        ['form input[required]', 'Pastura de prueba'],
        ['form textarea', ['-71.605, -13.515', '-71.575, -13.515', '-71.575, -13.49', '-71.605, -13.49'].join(String.fromCharCode(10))],
      ]) {
        const field = document.querySelector(selector)
        Object.getOwnPropertyDescriptor(Object.getPrototypeOf(field), 'value').set.call(field, value)
        field.dispatchEvent(new Event('input', { bubbles: true }))
      }
    })()`)
    await button('Revisar trazo')
    await until(() => run('Boolean(document.querySelector(".leaflet-container"))'), 'Leaflet por defecto')
    assert.equal(await run('performance.getEntriesByType("resource").some(entry => /TerrainMap-|maplibre-gl-worker-|terrain-pilot/.test(entry.name))'), false)
    await run('window.terrainStart = performance.now()')
    await button('Relieve 3D')
    await until(() => run('document.body.innerText.includes("Relieve no disponible") || (document.querySelector(".terrain-canvas")?.parentElement.getAttribute("aria-busy") === "false" && performance.getEntriesByType("resource").filter(entry => /terrain-pilot.*png/.test(entry.name)).length >= 4)'), 'teselas reales en MapLibre')
    assert.equal(await run('document.body.innerText.includes("Relieve no disponible")'), false)

    const readyMs = await run('Math.round(performance.now() - window.terrainStart)')
    if (!kbps) {
      await run('void (window.f055Terrain = document.querySelector(".terrain-canvas canvas"))')
      await keepStateChangingLanguage('window.f055Terrain === document.querySelector(".terrain-canvas canvas")')
    }
    const resources = await run(`performance.getEntriesByType("resource")
      .filter(entry => /TerrainMap-|maplibre-gl-worker-|terrain-pilot/.test(entry.name))
      .map(entry => ({ resource: new URL(entry.name).pathname.split('/').at(-1), bytes: entry.transferSize, endMs: Math.round(entry.responseEnd - window.terrainStart) }))`)
    await run('document.querySelector(".terrain-canvas").scrollIntoView({block:"center"})')
    assert.equal(await run('document.documentElement.scrollWidth <= innerWidth'), true)
    await saveShot('relieve-real-' + (kbps || 'escritorio'))
    const frameMs = await run(`new Promise(resolve => {
      let start
      let count = 0
      const rotate = document.querySelector('[aria-label="Controles del relieve"]').querySelectorAll('button')[2]
      const frame = time => {
        start ??= time
        if (++count > 12) return resolve(Math.round(time - start))
        rotate.click()
        requestAnimationFrame(frame)
      }
      requestAnimationFrame(frame)
    })`)
    await button('Mapa 2D')
    await until(() => run('!document.querySelector(".terrain-canvas canvas") && Boolean(document.querySelector(".leaflet-container"))'), 'liberación al volver a Leaflet')
    await button('Relieve 3D')
    await until(() => run('Boolean(document.querySelector(".terrain-canvas canvas"))'), 'reinicio del relieve')
    await run('document.querySelector(".terrain-canvas canvas").dispatchEvent(new Event("webglcontextlost", { cancelable: true }))')
    const returnedTo2D = () => run('document.body.innerText.includes("Relieve no disponible. Mostrando el mapa 2D.")')
    await until(returnedTo2D, 'degradación WebGL')
    if (!kbps) {
      await send('Network.setCacheDisabled', { cacheDisabled: true })
      await send('Network.setBlockedURLs', { urls: ['*/terrain-pilot/*.png'] })
      await button('Relieve 3D')
      await until(returnedTo2D, 'degradación al bloquear las teselas')
      await send('Network.setBlockedURLs', { urls: [] })
    }
    console.log(JSON.stringify({ kbps, readyMs, frameMs, resources, profile }))
  } else {
  if (mobility && !kbps) {
    await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 950, deviceScaleFactor: 1, mobile: false })
    await navigate('/terrain-lab.html')
    await until(() => run('Boolean(document.querySelector("#terrain"))'), 'laboratorio de terreno')
    await until(() => run('document.querySelector("#terrain").getContext("2d").getImageData(384, 280, 1, 1).data[3] > 0'), 'malla pintada')
    await saveShot('gps-terreno-sintetico')
    const rotations = await run(`(() => {
      const input = document.querySelector("#bearing");
      const start = performance.now();
      for (let bearing = 0; bearing < 180; bearing += 15) {
        input.value = bearing;
        input.dispatchEvent(new Event("input"));
      }
      document.querySelector("#reset").click();
      if (input.valueAsNumber !== 0) throw Error("Cámara de prueba sin restablecer");
      return Math.round((performance.now() - start) * 10) / 10;
    })()`)
    console.log('Laboratorio Canvas, 12 redibujos y restablecimiento (ms):', rotations)
    await send('Emulation.clearDeviceMetricsOverride')
  }
  let commit
  let migrationTab
  if (mobility && !sync) {
    await navigate('/pastoreo-worker.js')
    await until(() => run('location.pathname === "/pastoreo-worker.js"'), 'origen IndexedDB v2')
    await run(`new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real', 2);
      opening.onupgradeneeded = () => {
        opening.result.createObjectStore('drafts', { keyPath: 'slot' }).add({ slot: 'gps-migration-fixture' });
        opening.result.createObjectStore('outbox', { keyPath: 'id' }).add({ id: 'gps-receipt-fixture', state: 'confirmed',
          body: '{"fixture":true}', receipt: { id: 'gps-receipt-fixture', confirmedAt: 123 } });
      };
      opening.onerror = () => reject(opening.error);
      opening.onsuccess = () => { opening.result.close(); resolve() };
    })`)
  }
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
    const { targetId } = await send('Target.createTarget', { url: base + '/pastoreo-worker.js' })
    const otherTab = await connect(targetId)
    await until(() => run('location.pathname === "/pastoreo-worker.js"', otherTab), 'pestaña de IndexedDB v1')
    await run(`new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real', 1)
      opening.onerror = () => reject(opening.error)
      opening.onsuccess = () => {
        window.held = opening.result
        window.held.onversionchange = () => { window.versionChangeSeen = true }
        resolve()
      }
    })`, otherTab)
    migrationTab = { targetId, otherTab }
  }
  const opened = performance.now()
  await navigate('/rebano/nuevo')
  await until(() => run('Boolean(navigator.serviceWorker.controller && document.querySelector("#herd-name"))'), 'preparación')
  if (migrationTab) {
    const { targetId, otherTab } = migrationTab
    await until(() => run('window.versionChangeSeen', otherTab), 'versionchange v1')
    await run('document.querySelector("form details").open = true')
    await until(() => run('document.body.innerText.includes("Cierra las otras pestañas")'), 'migración bloqueada')
    await send('Target.closeTarget', { targetId })
    await navigate('/rebano/nuevo')
    await until(() => run('Boolean(document.querySelector("#herd-name"))'), 'reapertura tras migración')
  }
  console.log('Primera apertura y control del shell (ms):', Math.round(performance.now() - opened), { kbps })
  const manifest = await send('Page.getAppManifest')
  const install = JSON.parse(manifest.data)
  assert.equal(install.name, 'MichiqÑan')
  assert.equal(install.id, '/')
  assert.equal(install.start_url, '/')
  assert.equal(install.scope, '/')
  assert.equal(install.icons.filter(icon => icon.purpose === 'maskable').length, 2)
  await run(`const field = document.querySelector('#herd-name');
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(field, 'Rebaño sintético F05');
    field.dispatchEvent(new Event('input', { bubbles: true }));
    document.querySelector('form details').open = true`)
  const started = performance.now()
  await button('Guardar en este dispositivo')
  await until(() => run('document.body.innerText.includes("Borrador guardado en este dispositivo")'), 'guardado')
  console.log('Confirmación de guardado local (ms):', Math.round(performance.now() - started))
  if (sync) {
    await keepStateChangingLanguage('document.querySelector("#herd-name").value')
    const persisted = await run(`new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real')
      opening.onerror = () => reject(opening.error)
      opening.onsuccess = () => {
        const db = opening.result
        const rows = db.transaction('drafts').objectStore('drafts').getAll()
        rows.onsuccess = () => { db.close(); resolve(rows.result.map(row => row.slot)) }
      }
    })`)
    assert.equal(persisted.length, 4)
    assert.equal(await run('navigator.serviceWorker.controller.scriptURL.endsWith("/pastoreo-worker.js")'), true)
    await run(`window.realAdd = IDBObjectStore.prototype.add
      IDBObjectStore.prototype.add = function (...args) {
        if (this.name === 'outbox') throw new DOMException('Cuota de prueba', 'QuotaExceededError')
        return realAdd.apply(this, args)
      }
      window.fetchBeforeQuota = fetch
      window.quotaPosts = 0
      window.fetch = (...params) => {
        if (params[1]?.method === 'POST') window.quotaPosts++
        return window.fetchBeforeQuota(...params)
      }`)
    await button('Guardar rebaño')
    await until(() => run('document.body.innerText.includes("Falta espacio local")'), 'cuota antes de enviar')
    assert.equal(await run('window.quotaPosts'), 0)
    await saveShot('cuota-outbox')
    await run('IDBObjectStore.prototype.add = window.realAdd; window.fetch = window.fetchBeforeQuota')
    await run(`window.fetchBeforeLoss = fetch
      window.fetch = async (input, options) => {
        const response = await window.fetchBeforeLoss(input, options)
        if (options?.method === 'POST' && new URL(input, location.href).pathname.endsWith('/herds')) {
          window.committed = { status: response.status, body: options.body, result: await response.json() }
          throw new TypeError('Respuesta perdida en QA')
        }
        return response
      }`)
    await button('Volver a intentar')
    await until(() => run('Boolean(window.committed && document.body.innerText.includes("Trabajo pendiente"))'), 'respuesta perdida')
    commit = await run('window.committed')
    assert.equal(commit.status, 201)
    await navigate('/ajustes')
    await until(() => run('document.body.innerText.includes("Resultado por confirmar")'), 'estado incierto')
    await keepStateChangingLanguage('document.querySelector("#trabajo-pendiente .pending-list").innerText')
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
    if (!sync && !process.env.I04_OBSERVED) preview.kill()
    await unlink(join(profile, 'DevToolsActivePort'))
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
      const catalog = await fetch(base + '/api/v1/forecasts?domain=cordillera-blanca&mode=historical').then(response => response.json())
      const [snapshot] = catalog.forecasts
      const [west, south] = snapshot.grid.bbox
      const vertices = [[west - 0.002, south - 0.002], [west + 0.002, south - 0.002],
        [west + 0.002, south + 0.002], [west - 0.002, south + 0.002]]
      const name = 'Pastura F05.2 ' + crypto.randomUUID().slice(0, 8)
      await navigate('/rebano/pasturas')
      await button('Registrar pastura')
      await setField('form input[required]', name)
      await setField('form textarea', vertices.map(pair => pair.join(', ')).join('\n'))
      await keepStateChangingLanguage('[...document.querySelectorAll("form input, form textarea")].map(field => field.value)')
      await button('Revisar trazo')
      await button('Guardar')
      let zone
      await until(async () => {
        let cursor
        do {
          const query = new URLSearchParams({ limit: '100', ...(cursor ? { after: cursor } : {}) })
          const page = await fetch(base + '/domain-api/v1/zones?' + query).then(response => response.json())
          zone = page.zones?.find(item => item.name === name)
          cursor = page.next_cursor
        } while (!zone && cursor)
        return !!zone
      }, 'pastura persistida')
      const routeId = crypto.randomUUID()
      const route = await fetch(base + '/domain-api/v1/routes', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: routeId, name: 'Recorrido QA paginado', herd_id: herd.id, zone_id: zone.id,
          geometry: { type: 'LineString', coordinates: [vertices[0], vertices[1]] } }),
      })
      assert.equal(route.status, 201)

      await navigate('/planificador')
      for (const [index, value] of [[0, herd.id], [1, zone.id], [2, routeId], [3, snapshot.hours[0]], [4, snapshot.hours[0]]]) {
        const select = `document.querySelectorAll('.plan-alternative select')[${index}]`
        const options = () => run(`[...${select}?.options ?? []].map(option => option.value)`)
        await until(async () => (await options()).some(Boolean), 'opciones iniciales del plan')
        let pages = 1
        while (!(await options()).includes(value)) {
          const before = JSON.stringify(await options())
          assert.ok(index <= 2, 'Debe existir la hora del snapshot')
          assert.equal(await run(`(() => {
            const next = [...${select}.closest('.plan-choice').parentElement.querySelectorAll('button')]
              .find(button => button.textContent === 'Más opciones')
            if (!next) return false
            next.click()
            return true
          })()`), true, 'Debe existir otra página de referencias')
          await until(async () => {
            const current = await options()
            return current.some(Boolean) && JSON.stringify(current) !== before
          }, 'siguiente página del plan')
          pages++
        }
        if (index <= 2) {
          console.log('Referencia seleccionada ? ?ndice y página:', index, pages)
          if (process.env.F05_PAGINATION === '1') assert.ok(pages > 1)
        }
        await run(`(() => {
          const select = document.querySelectorAll('.plan-alternative select')[${index}]
          select.value = ${JSON.stringify(value)}
          select.dispatchEvent(new Event('change', { bubbles: true }))
        })()`)
      }
      await keepStateChangingLanguage('[...document.querySelectorAll(".plan-alternative select")].map(field => field.value)')
      await button('Evaluar alternativa')
      await until(() => run('Boolean(document.querySelector("#plan-results"))'), 'evaluación real')
      await run('document.querySelector("#plan-results").parentElement.querySelector("input[type=radio]")?.click()')
      await keepStateChangingLanguage(`({
        result: document.querySelector('#plan-results').parentElement.innerText,
        choice: document.querySelector('#plan-results').parentElement.querySelector('input:checked')?.value,
        references: [...document.querySelectorAll('.plan-alternative select')].map(field => field.value),
      })`)
      await run(`window.fetchBeforePlanLoss = fetch
        window.fetch = async (input, options) => {
          const response = await window.fetchBeforePlanLoss(input, options)
          if (options?.method === 'POST' && new URL(input, location.href).pathname.endsWith('/plans')) {
            window.planCommit = { status: response.status, body: options.body, id: (await response.json()).id }
            throw new TypeError('Respuesta perdida en QA')
          }
          return response
        }`)
      await button('Guardar alternativa elegida')
      await until(() => run('Boolean(window.planCommit && document.body.innerText.includes("Guardado sin confirmar"))'), 'plan incierto')
      const plan = await run('window.planCommit')
      assert.equal(plan.status, 201)
      await navigate('/ajustes')
      await run(`window.fetchBeforePlanRetry = fetch
        window.fetch = async (input, options) => {
          const response = await window.fetchBeforePlanRetry(input, options)
          if (options?.method === 'POST') window.planRepeated = { status: response.status, body: options.body }
          return response
        }`)
      await until(() => run('document.body.innerText.includes("Resultado por confirmar")'), 'plan recuperado en Ajustes')
      await delay(2100)
      await button('Conciliar envío')
      await until(() => run('document.body.innerText.includes("Abrir plan confirmado")'), 'recibo del plan')
      assert.deepEqual(await run('window.planRepeated'), { status: 200, body: plan.body })
      const plans = await fetch(base + '/domain-api/v1/plans?herd_id=' + herd.id).then(response => response.json())
      assert.deepEqual(plans.plans.map(item => item.id), [plan.id])

      await navigate('/rebano/nuevo')
      await until(() => run('Boolean(document.querySelector("#herd-name"))'), 'alta para fallo de recibo')
      await setField('#herd-name', 'Rebaño sintético con recibo interrumpido')
      await run(`window.realPut = IDBObjectStore.prototype.put
        IDBObjectStore.prototype.put = function (...args) {
          if (this.name === 'outbox' && args[0].state === 'confirmed') {
            window.receiptFailed = args[0].identity
            this.transaction.abort()
            throw new DOMException('Cuota de prueba', 'QuotaExceededError')
          }
          return realPut.apply(this, args)
        }`)
      await button('Guardar rebaño')
      await until(() => run('Boolean(window.receiptFailed && document.body.innerText.includes("Falta espacio local"))'), 'cuota después del recibo')
      const established = await run('window.receiptFailed')
      assert.equal((await fetch(base + '/domain-api/v1/herds/' + established)).status, 200)
      await navigate('/ajustes')
      await button('Conciliar envío')
      await until(() => run(`Boolean(document.querySelector('a[href="/rebano/${established}"]'))`), 'recibo tras aborto local')
      const queuedCase = async (kind, body, target, code, reason) => {
        const row = { schema: 1, id: crypto.randomUUID(), kind, target, identity: body.id,
          body: JSON.stringify(body), dependencies: [], created: Date.now(), attempts: 0, state: 'pending' }
        const access = action => run(`new Promise((resolve, reject) => {
          const opening = indexedDB.open('pastoreo-real');
          opening.onsuccess = () => {
            const db = opening.result;
            const tx = db.transaction('outbox', 'readwrite');
            const request = tx.objectStore('outbox').${action};
            tx.oncomplete = () => { db.close(); resolve(request.result) };
            tx.onabort = () => { db.close(); reject(tx.error) };
          };
          opening.onerror = () => reject(opening.error);
        })`)
        await access('add(' + JSON.stringify(row) + ')')
        await button('Actualizar lista')
        await button('Enviar registro')
        await until(() => run('document.body.innerText.includes(' + JSON.stringify(reason) + ')'), reason)
        const retained = await access('get(' + JSON.stringify(row.id) + ')')
        assert.deepEqual([retained.state, retained.failure.code, retained.attempts, retained.identity, retained.body],
          ['conflict', code, 1, row.identity, row.body])
      }
      const collision = { id: herd.id, name: 'Identidad ocupada F05.2', head_count: 3 }
      await queuedCase('herd', collision, undefined, 'id_conflict', 'El servicio conserva otra operación con la misma identidad.')
      await navigate('/rebano/nuevo')
      await until(() => run('Boolean(document.querySelector("#herd-name"))'), 'alta tras conflicto')
      await setField('#herd-name', collision.name)
      await button('Guardar para enviar después')
      await until(() => run('document.body.innerText.includes("Registro guardado en este dispositivo")'), 'identidad nueva preparada')
      await navigate('/ajustes')
      await button('Enviar registro')
      await until(() => run('document.body.innerText.includes("El servicio confirmó el registro")'), 'identidad nueva confirmada')
      const latest = await fetch(base + '/domain-api/v1/herds/' + herd.id).then(response => response.json())
      assert.notEqual(latest.name, collision.name)
      assert.equal((await fetch(base + '/domain-api/v1/herds/' + herd.id, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ operation_id: crypto.randomUUID(), base_version: latest.version, changes: { archived: true } }),
      })).status, 200)
      await queuedCase('observation', {
        kind: 'observation', id: crypto.randomUUID(), text: 'Observación para rebaño archivado', observed_at: '2026-12-08T12:30:00-05:00',
      }, herd.id, 'archived_record', 'Un registro requerido está archivado.')
      const afterArchive = await fetch(base + '/domain-api/v1/herds/' + herd.id + '/records').then(response => response.json())
      assert.deepEqual(afterArchive.records.map(row => row.id), history.records.map(row => row.id))
      console.log('Conflictos de identidad y archivo: cuerpos conservados, nueva alta confirmada y sin eventos duplicados.')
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
    for (const scale of [125, 200]) {
      await run(`document.documentElement.style.fontSize = "${scale}%";
        document.querySelector("#trabajo-pendiente").scrollIntoView()`)
      assert.equal(await run('document.documentElement.scrollWidth === innerWidth'), true)
      await saveShot('pendiente-texto-' + scale)
    }
    await send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 })
    await until(() => run('navigator.onLine'), 'conexión restablecida')
    assert.ok(await run('document.body.innerText.includes("Pendiente de envío")'))
    const confirmedHerds = '[...document.querySelectorAll("a")].filter(a => a.textContent === "Abrir rebaño confirmado").length'
    const initialConfirmed = await run(confirmedHerds)
    const { targetId } = await send('Target.createTarget', { url: base + '/ajustes' })
    const otherTab = await connect(targetId)
    await until(() => run('document.body.innerText.includes("Pendiente de envío")', otherTab), 'segunda pestaña')
    const countWrites = `window.posts = 0
      window.fetchBeforeRace = fetch
      window.fetch = (...params) => {
        if (params[1]?.method === 'POST') window.posts++
        return window.fetchBeforeRace(...params)
      }`
    await Promise.all([run(countWrites), run(countWrites, otherTab)])
    const click = '[...document.querySelectorAll("button")].find(b => b.textContent === "Enviar registro").click()'
    await Promise.all([run(click), run(click, otherTab)])
    await until(async () => (await Promise.all([run('document.body.innerText'), run('document.body.innerText', otherTab)]))
      .every(text => !text.includes('Procesando solicitud')), 'envíos simultáneos')
    assert.equal(await run('window.posts') + await run('window.posts', otherTab), 1)
    await send('Target.closeTarget', { targetId })
    await until(() => run(confirmedHerds + ' === ' + (initialConfirmed + 1)), 'confirmación diferida')
    const blocked = await run(`new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real')
      opening.onerror = () => reject(opening.error)
      opening.onsuccess = () => {
        const db = opening.result
        const tx = db.transaction('outbox', 'readwrite')
        const identity = crypto.randomUUID()
        tx.objectStore('outbox').add({
          schema: 1, id: crypto.randomUUID(), kind: 'herd', identity, dependencies: [crypto.randomUUID()],
          body: JSON.stringify({ id: identity, name: 'Dependencia sintética', head_count: 0 }),
          created: Date.now(), state: 'pending', attempts: 0,
        })
        tx.oncomplete = () => { db.close(); resolve(identity) }
        tx.onabort = () => { db.close(); reject(tx.error) }
      }
    })`)
    await button('Actualizar lista')
    await until(() => run('document.body.innerText.includes("Falta una operación requerida")'), 'dependencia ausente')
    assert.equal(await run('[...document.querySelectorAll("button")].find(b => b.textContent === "Enviar registro").disabled'), true)
    await run('document.querySelector("#trabajo-pendiente").scrollIntoView()')
    await saveShot('dependencia-bloqueada')
    await button('Cancelar envío')
    await until(() => run('document.body.innerText.includes("Envío cancelado")'), 'cancelación')
    assert.equal((await fetch(base + '/domain-api/v1/herds/' + blocked)).status, 404)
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
  if (!kbps && !sync) {
    await send('Storage.overrideQuotaForOrigin', { origin: base, quotaSize: 1 })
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
  if (sync) {
    const summary = (values) => {
      const sorted = values.toSorted((a, b) => a - b)
      const quartile = (q) => Number(sorted[Math.floor((sorted.length - 1) * q)].toFixed(2))
      return [quartile(0.25), quartile(0.5), quartile(0.75)]
    }
    for (const size of [10, 100, 1000]) {
      const values = await run(`(async () => {
        const db = await new Promise((resolve, reject) => {
          const opening = indexedDB.open('pastoreo-real')
          opening.onsuccess = () => resolve(opening.result)
          opening.onerror = () => reject(opening.error)
        })
        const tx = (mode, execute) => new Promise((resolve, reject) => {
          const transaction = db.transaction('outbox', mode)
          const result = execute(transaction.objectStore('outbox'))
          transaction.oncomplete = () => resolve(result?.result)
          transaction.onabort = () => reject(transaction.error)
        })
        const items = Array.from({ length: ${size} }, () => {
          const identity = crypto.randomUUID()
          return { schema: 1, id: crypto.randomUUID(), kind: 'herd', identity, dependencies: [],
            body: JSON.stringify({ id: identity, name: 'Sintético', head_count: 0 }),
            created: Date.now(), state: 'pending', attempts: 0 }
        })
        const write = [], read = []
        for (let i = 0; i < 7; i++) {
          let started = performance.now()
          await tx('readwrite', store => { for (const item of items) store.add(item) })
          write.push(performance.now() - started)
          started = performance.now()
          await tx('readonly', store => store.getAll())
          read.push(performance.now() - started)
          await tx('readwrite', store => { for (const item of items) store.delete(item.id) })
        }
        db.close()
        return { write, read, bytes: new TextEncoder().encode(JSON.stringify(items)).length }
      })()`)
      console.log({ size, bytes: values.bytes, writeMs: summary(values.write), readMs: summary(values.read) })
    }
    await send('Emulation.setCPUThrottlingRate', { rate: 4 })
    for (const rate of [128, 512, 2000]) {
      await send('Network.emulateNetworkConditions', { offline: false, latency: 150,
        downloadThroughput: rate * 125, uploadThroughput: rate * 125 })
      const times = await run(`(async () => {
        const values = []
        for (let i = 0; i < 5; i++) {
          const started = performance.now()
          const response = await fetch('/domain-api/v1/herds', { method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id: crypto.randomUUID(), name: 'Red sintética', head_count: 0 }) })
          if (response.status !== 201) throw new Error('Alta de red rechazada')
          await response.json()
          values.push(performance.now() - started)
        }
        return values
      })()`)
      console.log({ rate, smallMutationHttpMs: summary(times) })
    }
    console.log('Perfil y capturas sintéticas:', profile)
  }
  if (mobility) await verifyMobility({ send, run, navigate, button, until, saveShot, base, relay, connect, keepStateChangingLanguage, restartObservedBrowser: () => restartBrowser('-observed'), restartObservedDomain, preserveV2: !sync })
  console.log('Chrome verificó manifest, caché pública, navegación offline y recuperación y borrado explícitos.')
  }
} finally {
  domain?.kill()
  relay?.close()
  socket?.close()
  browser.kill()
  preview.kill()
}
