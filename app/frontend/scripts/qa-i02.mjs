import { spawn } from 'node:child_process'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { resolve, join } from 'node:path'
import assert from 'node:assert/strict'

const origin = 'http://127.0.0.1:' + (process.env.I02_PORT ?? '5173')
const output = resolve(process.env.I02_OUTPUT ?? '../../.local-runs/i02-browser')
const executable = process.env.I02_CHROME
if (!executable) throw new Error('Define I02_CHROME con la ruta de Chrome.')
await mkdir(output, { recursive: true })
const profile = await import('node:fs/promises').then(({ mkdtemp }) => mkdtemp(join(output, 'profile-')))
const chrome = spawn(executable, ['--headless', '--remote-debugging-port=0', '--no-first-run', '--disable-background-networking',
  '--user-data-dir=' + profile, 'about:blank'], { windowsHide: true })
const sleep = (ms) => new Promise((done) => setTimeout(done, ms))
async function waitFor(test, label) {
  for (let i = 0; i < 140; i++) {
    const result = await test()
    if (result) return result
    await sleep(100)
  }
  throw new Error('Tiempo agotado: ' + label)
}
let socket
try {
  const [port] = (await waitFor(() => readFile(join(profile, 'DevToolsActivePort'), 'utf8').catch(() => ''), 'Chrome')).split('\n')
  const pages = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json()
  socket = new WebSocket(pages.find((page) => page.type === 'page').webSocketDebuggerUrl)
  await new Promise((done, fail) => {
    socket.addEventListener('open', done, { once: true })
    socket.addEventListener('error', fail, { once: true })
  })
  let id = 0
  const pending = new Map()
  const errors = []
  let requests = new Map()
  socket.onmessage = ({ data }) => {
    const msg = JSON.parse(data)
    if (msg.method === 'Runtime.exceptionThrown') errors.push(msg.params.exceptionDetails.text)
    if (msg.method === 'Network.responseReceived') {
      const url = new URL(msg.params.response.url)
      if (url.origin === origin && /^\/(domain-api|api)\//.test(url.pathname)) {
        requests.set(msg.params.requestId, { path: url.pathname, status: msg.params.response.status, ms: msg.params.response.timing?.receiveHeadersEnd })
      }
    }
    if (msg.method === 'Network.loadingFinished' && requests.has(msg.params.requestId)) {
      requests.get(msg.params.requestId).transferred = msg.params.encodedDataLength
    }
    if (pending.has(msg.id)) {
      pending.get(msg.id)(msg)
      pending.delete(msg.id)
    }
  }
  const send = (method, params = {}) => new Promise((done, fail) => {
    pending.set(++id, ({ result, error }) => error ? fail(Error(error.message)) : done(result))
    socket.send(JSON.stringify({ id, method, params }))
  })
  const run = async (expression) => {
    const result = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
    if (result.exceptionDetails) throw Error(result.exceptionDetails.exception?.description ?? result.exceptionDetails.text)
    return result.result.value
  }
  const visible = (text) => waitFor(() => run(`document.body?.innerText.includes(${JSON.stringify(text)})`), text)
  const click = (text) => waitFor(() => run(`(() => {
    const element = [...document.querySelectorAll('button, a')].find(e => e.innerText.trim() === ${JSON.stringify(text)} && e.offsetWidth && !e.disabled);
    if (!element) return false; element.click(); return true;
  })()`), text)
  const field = (selector, value) => run(`(() => {
    const el = document.querySelector(${JSON.stringify(selector)});
    Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value').set.call(el, ${JSON.stringify(value)});
    el.dispatchEvent(new Event(el.tagName === 'SELECT' ? 'change' : 'input', { bubbles: true }));
  })()`)
  const go = async (path, text) => {
    await send('Page.navigate', { url: origin + path })
    await visible(text)
  }
  const screen = async (name) => {
    await writeFile(join(output, name + '.png'), Buffer.from((await send('Page.captureScreenshot', { captureBeyondViewport: true })).data, 'base64'))
  }
  const viewport = (width, height, mobile = false) => send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile })
  await send('Page.enable')
  await send('Runtime.enable')
  await send('Network.enable')
  await send('Network.setCacheDisabled', { cacheDisabled: true })
  await send('Network.setBlockedURLs', { urls: ['*://*.tile.openstreetmap.org/*', '*://*.basemaps.cartocdn.com/*'] })
  await viewport(1366, 900)

  if (process.env.I02_A11Y === '1') {
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] })
    await go('/rebano/nuevo', 'Cantidad de animales')
    await run("document.querySelector('#herd-name').focus()")
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
    assert.equal(await run('document.activeElement.id'), 'herd-count')
    assert.equal(await run("matchMedia('(prefers-reduced-motion: reduce)').matches"), true)
    const results = []
    for (const [width, height] of [[390,844],[844,390],[800,1000],[1366,900]]) {
      await viewport(width, height, width < 900)
      for (const zoom of [100,125,200]) {
        await run(`document.documentElement.style.zoom = '${zoom}%'`)
        results.push(await run(`({
          width:${width},height:${height},zoom:${zoom},
          scrollWidth:document.documentElement.scrollWidth,
          clientWidth:document.documentElement.clientWidth,
          controls:[...document.querySelectorAll('.herd-form input,.herd-form button')].map(e=>({label:e.labels?.[0]?.innerText??e.innerText, height:e.offsetHeight})),
          focus:getComputedStyle(document.querySelector('#herd-count')).outlineStyle,
          text:getComputedStyle(document.querySelector('#herd-count')).color,
          fill:getComputedStyle(document.querySelector('#herd-count')).backgroundColor,
        })`))
      }
    }
    for (const sample of results) {
      assert.ok(sample.scrollWidth <= sample.clientWidth + 1, JSON.stringify(sample))
      assert.ok(sample.controls.every((control) => control.label && control.height >= 48))
    }
    assert.ok(results.some((sample) => sample.focus !== 'none'))
    await writeFile(join(output, 'accessibility.json'), JSON.stringify(results, null, 2))
    await screen('20-registro-foco')
  } else if (process.env.I02_TERRITORY_BENCHMARK === '1') {
    await go('/rebano/pasturas', 'Registrar pastura')
    const rows = await run(`Promise.all([128,512,2000].flatMap(kbps => [5,100,2000].map(positions => ({kbps,positions}))).map(async ({kbps,positions}) => {
      const ring = Array.from({length:positions-1}, (_,i) => {
        const angle=2*Math.PI*i/(positions-1);
        return [-77.5+.032*Math.cos(angle), -9.2+.03*Math.sin(angle)];
      });
      const body={id:crypto.randomUUID(),name:'Medición territorial '+positions,geometry:{type:'Polygon',coordinates:[[...ring,ring[0]]]}};
      const response=await fetch('/domain-api/v1/zones',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      if(!response.ok) throw new Error(await response.text());
      return {kbps,positions,id:body.id};
    }))`)
    const results = []
    for (const kbps of [128, 512, 2000]) {
      const bytesPerSecond = kbps * 1000 / 8
      await send('Network.emulateNetworkConditions', { offline: false, latency: 150,
        downloadThroughput: bytesPerSecond, uploadThroughput: bytesPerSecond })
      await send('Emulation.setCPUThrottlingRate', { rate: 4 })
      for (const item of rows.filter((row) => row.kbps === kbps)) {
        const started = performance.now()
        try {
          // Navigate inside the SPA so the sample measures detail and deferred map, without reloading the shell.
          await run(`history.pushState(null, '', '/rebano/pasturas?registro=${item.id}'); dispatchEvent(new PopStateEvent('popstate'))`)
          await waitFor(() => run(`document.body?.innerText.includes('Medición territorial ${item.positions}') && !!document.querySelector('.herd-map svg path')`), 'trazo territorial')
          const memory = (await send('Runtime.getHeapUsage')).usedSize
          results.push({ kbps, positions: item.positions, ms: +(performance.now() - started).toFixed(1), heapUsedBytes: memory })
          await run("history.pushState(null, '', '/rebano/pasturas'); dispatchEvent(new PopStateEvent('popstate'))")
          await visible('Registrar pastura')
        } catch (error) {
          results.push({ kbps, positions: item.positions, result: String(error) })
        }
      }
    }
    await writeFile(join(output, 'territory-network.json'), JSON.stringify(results, null, 2))
    console.table(results)
  } else if (process.env.I02_ABSENT === 'weather') {
    const saved = JSON.parse(await readFile(join(output, 'records.json'), 'utf8'))
    await go(saved.herd, saved.edited)
    await visible('Conteo · 12 animales')
    await go('/', 'El servicio meteorológico no está disponible.')
    await screen('18-meteorologia-detenida')
  } else if (process.env.I02_ABSENT === 'domain') {
    await go('/mapa', 'Replay histórico')
    await waitFor(() => run('!!document.querySelector(".leaflet-container")'), 'mapa con dominio detenido')
    await go('/rebano', 'No obtuvimos confirmación')
    await screen('19-dominio-detenido')
  } else if (process.env.I02_RESUME === '1') {
    const saved = JSON.parse(await readFile(join(output, 'records.json'), 'utf8'))
    await go(saved.herd, saved.edited)
    await visible('12 animales')
    await visible('Observación sintética')
    await visible('Archivado')
    await go(saved.zone, saved.zoneName)
    await visible('Archivado')
    await go(saved.route, saved.routeName)
    await visible('Archivado')
    console.log('SQLite: navegador confirmó rebaño, historial, pastura y recorrido archivado tras el reinicio.')
  } else {
    const suffix = Date.now().toString().slice(-7)
    const name = 'Rebaño I02 ' + suffix
    const edited = 'Rebaño de ladera ' + suffix

    const latest = 'Rebaño vigente ' + suffix
    const zoneName = 'Pastura I02 ' + suffix
    const routeName = 'Recorrido I02 ' + suffix
    await go('/', 'El camino del pastor')
    await screen('01-inicio')
    assert.equal(await run('navigator.serviceWorker.controller === null'), true)
    await go('/mapa', 'Mapa')
    await waitFor(() => run('!!document.querySelector(".leaflet-container")'), 'mapa histórico')
    await screen('02-mapa')
    await go('/rebano', 'Rebaños registrados')
    await screen('03-rebanos')
    await click('Registrar rebaño')
    await visible('Cantidad de animales')
    await screen('04-registro')
    await field('#herd-name', name)
    await field('#herd-count', '0')
    await click('Guardar rebaño')
    await visible('0 animales')
    await screen('05-detalle')
    const herd = await run('location.pathname')

    await click('Editar nombre')
    await field('.herd-form input', edited)
    await screen('06-edicion')
    const herdApi = '/domain-api/v1/herds/' + herd.split('/').at(-1)
    const status = await run(`fetch(${JSON.stringify(herdApi)}, {
      method: 'PUT', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({operation_id:crypto.randomUUID(),base_version:1,changes:{name:'Edición concurrente sintética'}})
    }).then(r=>r.status)`)
    assert.equal(status, 200)
    await click('Guardar')
    await visible('Hay una modificación posterior')
    await screen('07-conflicto')
    await click('Consultar registro y revisar borrador')
    await visible('Registro actualizado')
    await run(`(() => {
      const original = window.fetch;
      window.fetch = async (url, options) => {
        const response = await original(url, options);
        if (options?.method === 'PUT' && response.ok) {
          window.fetch = original;
          throw new TypeError('Respuesta de prueba descartada después de la escritura');
        }
        return response;
      };
    })()`)
    await click('Guardar')
    await visible('No obtuvimos confirmación')
    await screen('08-interrupcion')
    const advanced = await run(`fetch(${JSON.stringify(herdApi)}, {
      method: 'PUT', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({operation_id:crypto.randomUUID(),base_version:3,changes:{name:${JSON.stringify(latest)}}})
    }).then(r=>r.status)`)
    assert.equal(advanced, 200)
    await click('Repetir solicitud')
    await visible(latest)

    await click('Registrar conteo')
    await field('input[inputmode=numeric]', '12')
    await field('input[type=datetime-local]', '2026-12-08T08:30')
    await screen('09-conteo')
    await click('Guardar')
    await visible('Conteo · 12 animales')
    await click('Añadir observación')
    await field('.herd-form textarea', 'Observación sintética')
    await field('input[type=datetime-local]', '2026-12-08T09:30')
    await click('Guardar')
    await visible('Observación sintética')
    await screen('10-historial')

    await click('Pasturas')
    await click('Registrar pastura')
    await field('.herd-form input', zoneName)
    await field('.herd-form textarea', '-77.5,-9.2\n-77.4,-9.2\n-77.4,-9.1')
    await click('Revisar trazo')
    await waitFor(() => run('!!document.querySelector(".leaflet-container")'), 'previsualización')
    await screen('11-editor')
    await click('Guardar')
    await visible('Registro guardado.')
    const zone = await run('location.pathname + location.search')
    await click('Editar')
    await field('.herd-form input', zoneName + ' editada')
    await click('Guardar')
    await visible(zoneName + ' editada')
    await screen('12-pastura')

    await click('Recorridos')
    await click('Registrar recorrido')
    await field('.herd-form input', routeName)
    await field('.herd-form textarea', '-77.5,-9.2\n-77.4,-9.1')
    await waitFor(() => run(`!!document.querySelector('select option[value="${herd.split('/').at(-1)}"]')`), 'opciones de rebaños')
    await field('.herd-form select', herd.split('/').at(-1))
    await field('.herd-form select:nth-of-type(1)', herd.split('/').at(-1))
    const zoneId = new URL(zone, origin).searchParams.get('registro')
    await run(`(() => {
      const select = document.querySelectorAll('.herd-form select')[1];
      select.value = ${JSON.stringify(zoneId)};
      select.dispatchEvent(new Event('change', {bubbles:true}));
    })()`)
    await click('Revisar trazo')
    await click('Guardar')
    await visible('Consultar rebaño vinculado')
    await visible('Consultar pastura vinculada')
    await screen('13-vinculos')
    const route = await run('location.pathname + location.search')
    await click('Archivar')
    await screen('14-confirmar-archivo')
    await click('Confirmar archivo')
    await visible('Archivado')
    await screen('15-archivado')
    await go(zone, zoneName + ' editada')
    await click('Archivar')
    await click('Confirmar archivo')
    await visible('Archivado')
    await go(herd, latest)
    await click('Archivar rebaño')
    await click('Confirmar archivo')
    await visible('Archivado')
    await writeFile(join(output, 'records.json'), JSON.stringify({ herd, edited: latest, zone, zoneName: zoneName + ' editada', route, routeName }))
    for (const [label, width, height] of [['movil', 390, 844], ['horizontal', 844, 390], ['tablet', 800, 1000]]) {
      await viewport(width, height, true)
      await go(herd, latest)
      await screen('16-' + label)
    }
    await viewport(1024, 800)
    for (const zoom of [125, 200]) {
      await run(`document.documentElement.style.zoom = '${zoom}%'`)
      await screen('17-ampliado-' + zoom)
    }
    console.log('Navegador I02: persistencia, conflicto, recibo tras interrupción, historial, territorio y archivo.')
  }
  assert.deepEqual(errors, [])
  await writeFile(join(output, process.env.I02_A11Y ? 'requests-accessibility.json' : process.env.I02_TERRITORY_BENCHMARK ? 'requests-territory-network.json' : process.env.I02_ABSENT ? 'requests-absent-' + process.env.I02_ABSENT + '.json' : process.env.I02_RESUME === '1' ? 'requests-restart.json' : 'requests.json'),
    JSON.stringify([...requests.values()], null, 2))
} finally {
  socket?.close()
  chrome.kill()
}
