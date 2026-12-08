import { spawn } from 'node:child_process'
import { readFile, writeFile, mkdtemp, mkdir, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'

const frontend = fileURLToPath(new URL('..', import.meta.url))
const root = resolve(frontend, '../..')
const output = resolve(process.env.I01_OUTPUT ?? join(root, '.local-runs/pastoreo-i01/final'))
const { I01_CHROME, PASTOREO_REPLAY, I01_PYTHON = 'python' } = process.env
if (!I01_CHROME || !PASTOREO_REPLAY) throw new Error('Set I01_CHROME and PASTOREO_REPLAY.')
await mkdir(output, { recursive: true })
const vite = join(frontend, 'node_modules/vite/bin/vite.js')
const profile = await mkdtemp(join(tmpdir(), 'pastoreo-i01-chrome-'))
const apiStart = performance.now()
let apiReadyMs
const api = spawn(I01_PYTHON, ['-m', 'app.weather_api', resolve(PASTOREO_REPLAY), '--port', '18303', '--origin', 'http://127.0.0.1:18302'], {
  cwd: root, windowsHide: true,
})
api.stdout.once('data', () => { apiReadyMs = performance.now() - apiStart })
const dev = spawn(process.execPath, [vite, ...(process.env.I01_PREVIEW === '1' ? ['preview'] : []),
  '--host', '127.0.0.1', '--port', '18302', '--strictPort'], {
  cwd: frontend, windowsHide: true,
  env: { ...process.env, VITE_API_BASE_URL: 'http://127.0.0.1:18303/api', VITE_ENABLE_MOCKS: 'false', VITE_WEATHER_MODE: 'historical' },
})
const chrome = spawn(I01_CHROME, [
  '--headless', '--remote-debugging-port=0', '--no-first-run', '--no-default-browser-check',
  '--disable-background-networking', '--user-data-dir=' + profile, 'about:blank',
], { windowsHide: true })
for (const process of [dev, api]) {
  process.stdout?.on('data', (out) => console.log(String(out).trim()))
  process.stderr?.on('data', (out) => console.error(String(out).trim()))
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
async function waitFor(read, description) {
  for (let tries = 0; tries < 700; tries += 1) {
    try { const result = await read(); if (result) return result } catch (error) { if (tries === 699) throw error }
    await sleep(75)
  }
  throw new Error('Timed out: ' + description)
}

let socket
try {
  await waitFor(async () => (await fetch('http://127.0.0.1:18302')).ok, 'Vite dev')

  await waitFor(() => apiReadyMs, 'backend')
  const [port] = (await waitFor(() => readFile(join(profile, 'DevToolsActivePort'), 'utf8'), 'Chrome')).split('\n')
  const targets = await (await fetch('http://localhost:' + port + '/json/list')).json()
  socket = new WebSocket(targets.find((item) => item.type === 'page').webSocketDebuggerUrl)
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true })
    socket.addEventListener('error', reject, { once: true })
  })
  let id = 0
  const pending = new Map()
  const exceptions = []
  const apiRequests = []
  socket.onmessage = ({ data }) => {
    const message = JSON.parse(data)
    if (message.method === 'Runtime.exceptionThrown') exceptions.push(message.params.exceptionDetails)
    if (message.method === 'Network.responseReceived') {
      const { url, status, headers } = message.params.response
      if (url.startsWith('http://127.0.0.1:18303/api/')) {
        const length = Object.entries(headers).find(([key]) => key.toLowerCase() === 'content-length')?.[1]
        apiRequests.push({ route: new URL(url).pathname.split('/').at(-1), status, bytes: Number(length) })
      }
    }
    const callback = pending.get(message.id)
    if (callback) { pending.delete(message.id); callback(message) }
  }
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    pending.set(++id, ({ result, error }) => error ? reject(new Error(error.message)) : resolve(result))
    socket.send(JSON.stringify({ id, method, params }))
  })
  await send('Runtime.enable')
  await send('Network.enable')
  const evaluate = async (expression) => {
    const result = await send('Runtime.evaluate', { expression, returnByValue: true })
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description)
    return result.result.value
  }
  const visible = (text) => waitFor(() => evaluate('document.body.innerText.includes(' + JSON.stringify(text) + ')'), text)
  const nav = async (pathname) => {
    await evaluate('[...document.querySelectorAll("nav a")].find(a => new URL(a.href).pathname === ' + JSON.stringify(pathname) + ').click()')
    await waitFor(() => evaluate('location.pathname === ' + JSON.stringify(pathname)), pathname)
  }
  const size = (width, height, mobile) => send('Emulation.setDeviceMetricsOverride', { width, height, mobile, deviceScaleFactor: 1 })
  const screenshot = async (filename) => {
    const { data } = await send('Page.captureScreenshot', { format: 'png' })
    await writeFile(join(output, filename), Buffer.from(data, 'base64'))
  }
  const layout = async () => {
    const state = await evaluate('({ width: document.documentElement.clientWidth, scroll: document.documentElement.scrollWidth, nav: getComputedStyle(document.querySelector("nav")).position, small: [...document.querySelectorAll("nav a")].some(a => a.getBoundingClientRect().height < 44) })')
    assert.equal(state.scroll, state.width)
    assert.equal(state.small, false)
    return state.nav
  }


  const base = 'http://127.0.0.1:18302'
  const afterNavigation = async (navigate) => {
    const previous = await evaluate('performance.timeOrigin')
    await navigate()
    await waitFor(() => evaluate('performance.timeOrigin !== ' + previous
      + ' && document.readyState !== "loading"'), 'navigation')
  }
  const target = (path) => afterNavigation(() => send('Page.navigate', { url: base + path }))
  const noTiles = '*://tile.openstreetmap.org/*'
  await send('Network.setBlockedURLs', { urls: [noTiles] })
  await send('Network.setCacheDisabled', { cacheDisabled: true })
  const canvas = () => waitFor(() => evaluate('Boolean(document.querySelector(".leaflet-overlay-pane canvas"))'), 'weather canvas')
  const time = (selector) => waitFor(() => evaluate('document.querySelector(' + JSON.stringify(selector) + ')?.dateTime'), selector)
  const mapTime = () => time('.map-legend time')
  const paint = () => send('Runtime.evaluate', {
    expression: 'new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(performance.now()))))',
    awaitPromise: true, returnByValue: true,
  }).then(response => response.result.value)
  const timed = async (action, condition) => {
    const start = await evaluate('performance.now()')
    await action()
    await condition()
    return Math.round(await paint() - start)
  }
  const change = (index, value) => evaluate('(() => { const s = document.querySelectorAll("select")[' + index
    + ']; s.value = ' + JSON.stringify(value) + '; s.dispatchEvent(new Event("change", { bubbles: true })); })()')
  const atHour = (hour) => waitFor(() => evaluate('document.querySelector(".map-legend time")?.dateTime === '
    + JSON.stringify(hour)), hour)
  const mode = process.env.I01_PREVIEW === '1' ? 'preview' : 'dev'
  const run = { mode, browser: await send('Browser.getVersion'), backendStartupMs: Math.round(apiReadyMs),
    timings: {}, profiles: [], requests: apiRequests }
  await size(1440, 900, false)
  for (let i = 0; i < 5; i++) {
    await target('/')
    await visible('Planifica tu pastoreo')
    await waitFor(() => evaluate('Boolean(document.querySelector(".weather-body .metrics"))'), 'Home metrics')
    ;(run.timings.home ??= []).push(Math.round(await paint()))
    if (i === 0) await screenshot('01-inicio-escritorio.png')
    await target('/mapa')
    await canvas()
    ;(run.timings.canvas ??= []).push(Math.round(await paint()))
  }

  assert.equal(await evaluate('document.querySelector("select").options.length'), 264)
  const forecast = await (await fetch('http://127.0.0.1:18303/api/v1/forecasts?mode=historical&domain=cordillera-blanca')).json()
  const block = forecast.forecasts[0]
  assert.equal(block.model, 'M03@1')
  assert.deepEqual([block.issued_at, block.acquired_at, block.generated_at], [null, null, null])
  const gap = block.hours.indexOf('2024-07-30T21:00:00Z')
  assert.equal(block.hours[gap + 1], '2024-08-01T00:00:00Z')
  await visible('Replay histórico')
  await visible('Grilla WRF de 3 km')
  await screenshot('02-mapa-escritorio.png')
  const mapCenter = await evaluate('(() => { const r = document.querySelector(".leaflet-container").getBoundingClientRect(); return {x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2)} })()')
  for (const type of ['mousePressed', 'mouseReleased']) {
    await send('Input.dispatchMouseEvent', { ...mapCenter, type, button: 'left', clickCount: 1 })
  }
  await visible('Celda más cercana')
  for (let i = 0; i < 5; i++) {
    const next = block.hours[i + 1]
    ;(run.timings.uncachedHour ??= []).push(await timed(() => change(0, String(i + 1)), () => atHour(next)))
    ;(run.timings.cachedHour ??= []).push(await timed(() => change(0, '0'), () => atHour(block.hours[0])))
    const layer = i % 2 ? 'T' : 'RH'
    const name = i % 2 ? 'Temperatura (°C)' : 'Humedad relativa (%)'
    ;(run.timings.layer ??= []).push(await timed(() => change(1, layer), () => visible(name)))
    const button = 'document.querySelector("form button")'
    const center = [block.grid.bbox[0] + (block.grid.bbox[2] - block.grid.bbox[0]) / 2,
      block.grid.bbox[1] + (block.grid.bbox[3] - block.grid.bbox[1]) / 2]
    await evaluate('document.querySelector("[name=lon]").value=' + String(center[0] + i * .001)
      + '; document.querySelector("[name=lat]").value=' + String(center[1]))
    ;(run.timings.point ??= []).push(await timed(() => evaluate(button + '.click()'), () => visible('Celda más cercana')))
  }
  await change(1, 'wind')
  await visible('Rapidez del viento (m/s)')
  await screenshot('03-viento-selector.png')
  const gapURL = '?bloque=' + block.forecast_id + '&hora='
  await target('/mapa' + gapURL + encodeURIComponent(block.hours[gap]))
  await atHour(block.hours[gap])
  await evaluate('document.querySelector("[aria-label=Siguiente]").click()')
  await atHour(block.hours[gap + 1])
  await change(0, String(gap))
  await waitFor(() => evaluate('document.querySelector("select")?.value === ' + JSON.stringify(String(gap))), 'previous selection')
  await change(0, String(gap + 1))
  await atHour(block.hours[gap + 1])
  await afterNavigation(() => send('Page.reload'))
  await atHour(block.hours[gap + 1])
  assert.match(await evaluate('document.querySelector(".map-legend time").textContent'), /31 de julio.*(?:19:00|7:00.*p\.)/)
  await evaluate('document.querySelector("form button").click()')
  await visible('Celda más cercana')
  const point = await evaluate('document.querySelector(".map-panel .metrics").innerText')
  await evaluate('document.querySelector("#point-title").scrollIntoView({block:"center"})')
  await screenshot('04-punto.png')
  await nav('/')
  assert.equal(await time('.weather-meta time'), block.hours[gap + 1])
  await waitFor(() => evaluate('Boolean(document.querySelector(".weather-body .metrics"))'), 'Home metrics')
  assert.equal(await evaluate('document.querySelector(".weather-body .metrics").innerText'), point)
  await target('/mapa' + gapURL + encodeURIComponent('2024-07-31T00:00:00Z'))
  await visible('Hora del enlace no disponible')
  assert.equal(await evaluate('document.querySelectorAll(".map-legend").length'), 0)
  await target('/' + gapURL + encodeURIComponent('2024-07-31T00:00:00Z'))
  await visible('Hora del enlace no disponible')
  assert.equal(await evaluate('document.querySelectorAll(".weather-body .metrics").length'), 0)
  await size(375, 812, true)
  await target('/')
  await waitFor(() => evaluate('Boolean(document.querySelector(".weather-body .metrics"))'), 'Home metrics')
  await layout()
  await screenshot('05-inicio-movil.png')
  await target('/mapa')
  await canvas()
  await layout()
  await screenshot('06-mapa-movil.png')
  await visible('Algunas teselas')
  await evaluate('document.querySelector(".map-actions").scrollIntoView({block:"center"})')
  await screenshot('07-sin-teselas.png')
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 1 })
  await evaluate('document.querySelector(".leaflet-container").scrollIntoView({block:"center"})')
  const tap = await evaluate('(() => { const r = document.querySelector(".leaflet-container").getBoundingClientRect(); return {x: Math.round(r.x+r.width/2),y: Math.round(r.y+r.height/2)} })()')
  await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [tap] })
  await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] })
  await visible('Celda más cercana')
  await send('Emulation.setTouchEmulationEnabled', { enabled: false })
  await evaluate('document.querySelector("[name=lon]").value="-80"; document.querySelector("form button").click()')
  await visible('Sin cobertura en el punto')
  await evaluate('document.querySelector("form").scrollIntoView({block:"center"})')
  await screenshot('08-fuera-cobertura.png')
  for (const [width, height, label] of [[667, 375, '09-horizontal'], [768, 1024, '10-tablet']]) {
    await size(width, height, true)
    await evaluate('document.documentElement.style.fontSize = "125%"; window.scrollTo(0,0)')
    await layout()
    await screenshot(label + '.png')
  }
  await size(375, 812, true)
  await evaluate('document.documentElement.style.fontSize = "200%"; window.scrollTo(0,0)')
  await layout()
  await screenshot('11-texto-200.png')
  await evaluate('document.documentElement.style.fontSize = ""')
  await send('Input.dispatchKeyEvent', {type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9})
  await send('Input.dispatchKeyEvent', {type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9})
  assert.equal(await evaluate('document.activeElement.matches(":focus-visible")'), true)
  assert.equal(await evaluate('Boolean(navigator.serviceWorker.controller) || document.body.innerText.includes("Datos simulados")'), false)
  run.heapBytes = await evaluate('performance.memory?.usedJSHeapSize')
  const apiRoot = 'http://127.0.0.1:18303/api/v1/forecasts'
  const query = new URLSearchParams({ bbox: block.grid.bbox.join(','), valid_at: block.hours[0], variables: 'RH,T,U,V' })
  const gridUrl = apiRoot + '/' + block.forecast_id + '/grid?' + query
  run.gridTransfer = { identity: [], gzip: [] }
  for (const encoding of ['identity', 'gzip']) {
    for (let i = 0; i < 7; i++) {
      const start = performance.now()
      const response = await fetch(gridUrl, { headers: { 'Accept-Encoding': encoding } })
      assert.equal(response.status, 200)
      const decoded = (await response.arrayBuffer()).byteLength
      run.gridTransfer[encoding].push({ bytes: Number(response.headers.get('content-length')),
        decoded, ms: Math.round((performance.now() - start) * 10) / 10 })
    }
  }
  assert.equal(run.gridTransfer.identity[0].decoded, run.gridTransfer.gzip[0].decoded)
  assert.ok(run.gridTransfer.gzip[0].bytes < run.gridTransfer.identity[0].bytes)

  if (mode === 'preview') {
    await send('Emulation.setCPUThrottlingRate', { rate: 4 })
    for (const kbps of [128, 512, 2000]) {
      await send('Network.emulateNetworkConditions', {
        offline: false, latency: 150, downloadThroughput: kbps * 125, uploadThroughput: kbps * 125,
      })
      const sample = { kbps, latencyMs: 150, cpuRate: 4, home: [], canvas: [] }
      for (let i = 0; i < 3; i++) {
        await target('/')
        await waitFor(() => evaluate('Boolean(document.querySelector(".weather-body .metrics"))'), 'slow Home')
        sample.home.push(Math.round(await paint()))
        await target('/mapa')
        await canvas()
        sample.canvas.push(Math.round(await paint()))
      }
      run.profiles.push(sample)
    }
    await send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 })
    await send('Emulation.setCPUThrottlingRate', { rate: 1 })
  }

  await send('Network.setBlockedURLs', { urls: ['*://127.0.0.1:18303/*', noTiles] })
  await target('/mapa')
  await visible('Conexión interrumpida')
  assert.equal(await evaluate('document.querySelectorAll(".leaflet-container").length'), 0)
  await screenshot('12-error-de-conexion.png')
  await send('Network.setBlockedURLs', { urls: [noTiles] })
  const stopped = new Promise(resolve => api.once('exit', resolve))
  api.kill()
  await stopped
  await target('/')
  await visible('Conexión interrumpida')
  assert.equal(await evaluate('document.querySelectorAll(".weather-body .metrics").length'), 0)
  assert.deepEqual(exceptions, [])
  await writeFile(join(output, 'metrics-' + mode + '.json'), JSON.stringify(run, null, 2))
  console.log(`Replay QA (${mode}) passed; evidence: ${join(output, 'metrics-' + mode + '.json')}`)
} finally {
  socket?.close()
  for (const process of [chrome, dev, api]) process.kill()
  await rm(profile, { recursive: true, force: true, maxRetries: 12, retryDelay: 350 }).catch(() => {})
}
