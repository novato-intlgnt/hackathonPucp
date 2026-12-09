import assert from 'node:assert/strict'

export async function verifyGeofence({ send, run, navigate, button, until, saveShot, connect, base, restartBrowser }) {
  const includes = (text, target) => run('document.body.innerText.includes(' + JSON.stringify(text) + ')', target)
  const has = text => until(() => includes(text), text)
  const route = '/rebano/pasturas'
  async function setup() {
    await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 900, deviceScaleFactor: 1, mobile: true })
    await send('Page.enable')
    await send('Page.addScriptToEvaluateOnNewDocument', { source: `
      (() => {
      let now = Date.now()
      Date.now = () => now
      let callback
      window.gpsStarts = 0
      window.fakeFix = (longitude, accuracy = 3) => {
        now += 5000
        callback?.({ timestamp: now, coords: { longitude, latitude: -13.502,
          accuracy, altitude: null, altitudeAccuracy: null, speed: null, heading: null } })
      }
      Object.defineProperties(navigator.geolocation, {
        watchPosition: { value: next => { callback = next; return ++window.gpsStarts } },
        clearWatch: { value: () => { callback = undefined } },
      })
      })()
    ` })
  }
  await setup()
  await navigate('/pastoreo-worker.js')
  await until(() => run('location.pathname === "/pastoreo-worker.js"'), 'origen IndexedDB v3')
  const priorRows = {
    drafts: { slot: 'f054-draft', payload: { name: 'Borrador v3' } },
    outbox: { id: 'f054-pending', state: 'unknown', body: '{"schema":1}', baseRevision: 2 },
    mobility: { sessionId: 'f054-route', acquiredAt: 1000, state: 'stopped', coordinates: [-71.6, -13.5] },
  }
  await run(`new Promise((resolve, reject) => {
    const opening = indexedDB.open('pastoreo-real', 3)
    opening.onupgradeneeded = () => {
      const db = opening.result
      const rows = ${JSON.stringify(priorRows)}
      db.createObjectStore('drafts', { keyPath: 'slot' }).add(rows.drafts)
      db.createObjectStore('outbox', { keyPath: 'id' }).add(rows.outbox)
      const mobility = db.createObjectStore('mobility', { keyPath: ['sessionId', 'acquiredAt'] })
      mobility.createIndex('state', 'state')
      mobility.add(rows.mobility)
    }
    opening.onerror = () => reject(opening.error)
    opening.onsuccess = () => { opening.result.close(); resolve() }
  })`)
  await navigate(route)
  await has('Supervisión de pastura')
  const pasture = await run(`(async () => {
    const id = crypto.randomUUID()
    const geometry = { type: 'Polygon', coordinates: [[[-71.605, -13.51], [-71.58, -13.51],
      [-71.58, -13.49], [-71.605, -13.49], [-71.605, -13.51]]] }
    const response = await fetch('/domain-api/v1/zones', { method: 'POST',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id, name: 'Pastura F05.4', geometry }) })
    if (response.status !== 201) throw Error(await response.text())
    return await response.json()
  })()`)
  await navigate(route + '?registro=' + pasture.id)
  const prepare = 'Preparar copia offline de Pastura F05.4'
  await has(prepare)
  await run(`window.savedPut = IDBObjectStore.prototype.put
    IDBObjectStore.prototype.put = function (...args) {
      if (this.name === 'geofence') throw new DOMException('synthetic quota', 'QuotaExceededError')
      return window.savedPut.apply(this, args)
    }`)
  await button(prepare)
  await has('Falta espacio')
  await run('IDBObjectStore.prototype.put = window.savedPut')
  await button(prepare)
  await has('Copia local de la revisión')
  const migrated = await run(`(async () => {
    const db = await new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real')
      opening.onsuccess = () => resolve(opening.result)
      opening.onerror = () => reject(opening.error)
    })
    const names = ['drafts', 'outbox', 'mobility']
    const tx = db.transaction(names)
    const rows = await Promise.all(names.map(name => new Promise((resolve, reject) => {
      const request = tx.objectStore(name).getAll()
      request.onsuccess = () => resolve([name, request.result])
      request.onerror = () => reject(request.error)
    })))
    db.close()
    return { version: db.version, rows: Object.fromEntries(rows) }
  })()`)
  assert.deepEqual(migrated, { version: 4, rows: Object.fromEntries(Object.entries(priorRows).map(([name, row]) => [name, [row]])) })
  await until(() => run('Boolean(navigator.serviceWorker.controller)'), 'control PWA')
  assert.equal(await run('window.gpsStarts'), 0)
  const offline = enabled => send('Network.emulateNetworkConditions', {
    offline: enabled, latency: 0, downloadThroughput: -1, uploadThroughput: -1,
  })
  await offline(true)
  await navigate(route)
  await has('Copia local de la revisión')
  const start = async (text = 'Iniciar supervisión') => {
    await until(() => run('Boolean(document.querySelector(".geofence-consent input"))'), text)
    await run('document.querySelector(".geofence-consent input").focus()')
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 })
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 })
    await button(text)
    await until(() => run('window.gpsStarts > 0'), 'GPS sintético')
  }
  const point = (lon, accuracy) => run('window.fakeFix(' + lon + ',' + (accuracy ?? 3) + ')')
  await start()
  await point(-71.6048)
  await has('El dispositivo está dentro')
  await run('document.querySelector(".language-disclosure summary").focus()')
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 })
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 })
  await until(() => run('document.querySelector(".language-disclosure").open'), 'control de idioma por teclado')
  for (const locale of ['quz-PE', 'es-PE']) {
    await run(`(() => {
      const quick = document.querySelector('#quick-language')
      quick.focus()
      quick.value = '${locale}'
      quick.dispatchEvent(new Event('change', { bubbles: true }))
    })()`)
    await until(() => run(`Boolean(document.querySelector("#quick-language-status").textContent) === ${locale === 'quz-PE'}`), locale)
    assert.equal(await run('document.activeElement.id'), 'quick-language')
    assert.equal(await run('window.gpsStarts'), 1)
    await has('El dispositivo está dentro')
  }
  await run('document.querySelector(".language-disclosure").open = false')
  await offline(false)
  const settings = await send('Target.createTarget', { url: base + '/ajustes', background: true })
  try {
    const tab = await connect(settings.targetId)
    await until(() => run('Boolean(document.querySelector("#interface-language"))', tab), 'selector de idioma')
    const changedAt = performance.now()
    await run(`const select = document.querySelector('#interface-language')
      select.value = 'quz-PE'
      select.dispatchEvent(new Event('change', { bubbles: true }))`, tab)
    await until(() => includes('Los textos siguen en español', tab), 'fallback de idioma')
    console.log('Cambio de idioma y aviso (ms):', Math.round(performance.now() - changedAt))
    assert.equal(await run('document.documentElement.lang'), 'es-PE')
    assert.equal(await run('window.gpsStarts'), 1)
    await has('El dispositivo está dentro')
    await saveShot('f055-language-active-geofence')
  } finally {
    await send('Target.closeTarget', { targetId: settings.targetId })
  }
  await offline(true)
  await has('Último estado territorial confirmado')
  await run("window.renderStarted = performance.now(); document.querySelector('.geofence-panel summary').click()")
  await until(() => run('Boolean(document.querySelector(".leaflet-container"))'), 'mapa Leaflet offline')
  const renderMs = await run('Math.round(performance.now() - window.renderStarted)')
  await point(-71.60501, 20)
  await has('ubicación es indeterminada')
  for (let i = 0; i < 4; i++) await point(-71.6052)
  await has('Salida del dispositivo confirmada')
  for (let i = 0; i < 4; i++) await point(-71.6048)
  await has('Entrada del dispositivo confirmada')
  const history = await run(`new Promise((resolve, reject) => {
    const request = indexedDB.open('pastoreo-real')
    request.onerror = reject
    request.onsuccess = () => {
      const db = request.result
      const load = db.transaction('geofence').objectStore('geofence').get('territory')
      load.onsuccess = () => { db.close(); resolve(load.result.events) }
      load.onerror = reject
    }
  })`)
  assert.deepEqual(history.map(event => event.type), ['started', 'exit', 'entry'])
  assert.equal(await run('document.documentElement.scrollWidth <= innerWidth'), true)
  await run('document.getElementById("geofence-heading").scrollIntoView()')
  await saveShot('f054-offline-mobile')
  await offline(false)
  await run('document.querySelector("[aria-labelledby=geofence-heading]").scrollIntoView()')
  await run("[...document.querySelectorAll('[aria-labelledby=geofence-heading] button')].find(button => button.textContent === 'Relieve 3D').click()")
  await until(() => run('Boolean(document.querySelector("[aria-labelledby=geofence-heading] .terrain-canvas canvas")) || document.querySelector("[aria-labelledby=geofence-heading]").innerText.includes("Relieve no disponible")'), 'adaptador 3D')
  await until(() => run('document.querySelector("[aria-labelledby=geofence-heading] .terrain-canvas")?.parentElement.getAttribute("aria-busy") === "false" && performance.getEntriesByType("resource").some(entry => /terrain-pilot.*png/.test(entry.name))'), 'MapLibre y teselas listos')
  await run('document.querySelector("[aria-labelledby=geofence-heading] .terrain-canvas").scrollIntoView({ block: "center" })')
  await saveShot('f054-terrain-mobile')
  await run('document.querySelector("[aria-labelledby=geofence-heading] canvas").dispatchEvent(new Event("webglcontextlost", { cancelable: true }))')
  await until(() => run('document.querySelector("[aria-labelledby=geofence-heading]").innerText.includes("Relieve no disponible")'), 'retorno 2D de geocerca')
  assert.equal(await run('window.gpsStarts'), 1)
  await has('El dispositivo está dentro')
  await offline(true)
  await run("document.documentElement.style.fontSize = '200%'")
  assert.equal(await run('document.documentElement.scrollWidth <= innerWidth'), true)
  await run("document.documentElement.style.fontSize = ''")
  const timings = await run(`(async () => {
    const db = await new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real')
      opening.onsuccess = () => resolve(opening.result)
      opening.onerror = () => reject(opening.error)
    })
    const transaction = (mode, execute) => new Promise((resolve, reject) => {
      const tx = db.transaction('geofence', mode)
      const request = execute(tx.objectStore('geofence'))
      tx.oncomplete = () => resolve(request.result)
      tx.onabort = () => reject(tx.error)
    })
    const fence = await transaction('readonly', store => store.get('territory'))
    const synthetic = { ...fence, slot: 'synthetic-benchmark', events: Array.from({ length: 200 },
      (_, i) => ({ ...fence.events[1], id: String(i) })) }
    const write = [], read = []
    for (let i = 0; i < 9; i++) {
      let start = performance.now()
      await transaction('readwrite', store => store.put(synthetic))
      write.push(performance.now() - start)
      start = performance.now()
      await transaction('readonly', store => store.get(synthetic.slot))
      read.push(performance.now() - start)
    }
    await transaction('readwrite', store => store.delete(synthetic.slot))
    db.close()
    return { write, read, eventBytes: new TextEncoder().encode(JSON.stringify(fence.events[1])).length,
      recordBytes: new TextEncoder().encode(JSON.stringify(synthetic)).length }
  })()`)
  const quartiles = list => [2, 4, 6, 8].map(rank => +list.toSorted((a, b) => a - b)[rank].toFixed(2))
  console.log({ renderMs, eventBytes: timings.eventBytes, recordBytes: timings.recordBytes,
    writeMs: quartiles(timings.write), readMs: quartiles(timings.read) })

  const { targetId } = await send('Target.createTarget', { url: base + route, background: true })
  const other = await connect(targetId)
  try {
    const locked = await run(`navigator.locks.request('pastoreo-geofence-real', { ifAvailable: true }, lock => !lock)`, other)
    assert.equal(locked, true, 'solo una pestaña supervisa la revisión')
  } finally {
    await send('Target.closeTarget', { targetId })
  }

  await run(`[...document.querySelectorAll('a')].find(link => link.pathname === '/rebano/recorridos').click()`)
  await has('Ubicación y recorrido observado')
  await button('Iniciar recorrido')
  await until(() => includes('Registro activo'), 'registro GPS simultáneo')
  assert.equal(await run('window.gpsStarts'), 1)
  await point(-71.60481)
  await run(`window.dispatchEvent(new Event('pagehide'))`)
  await run(`[...document.querySelectorAll('a')].find(link => link.pathname === '/rebano/pasturas').click()`)
  await has('Puedes reanudar')
  await offline(false)
  const reopenStarted = performance.now()
  send = await restartBrowser('-geofence')
  await setup()
  await offline(true)
  await navigate(route)
  await has('Puedes reanudar')
  console.log('Reinicio de Chromium y reapertura offline de geocerca (ms):', Math.round(performance.now() - reopenStarted))
  await start('Reanudar supervisión')
  await point(-71.6052)
  await has('Cambio observado después de una interrupción')
  await offline(false)
  await run(`(async () => {
    const response = await fetch('/domain-api/v1/zones/${pasture.id}', { method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ operation_id: crypto.randomUUID(), base_version: ${JSON.stringify(pasture.version)},
        changes: { name: 'Pastura F05.4 revisada' } }) })
    if (!response.ok) throw Error(await response.text())
    window.dispatchEvent(new Event('online'))
  })()`)
  await has('La revisión guardada ya no coincide')
  await button('Eliminar copia e historial')
  await button('Confirmar eliminación local')
  await has('Selecciona una pastura activa')
  await offline(true)
  await navigate('/ajustes')
  await until(() => run('document.querySelector("#interface-language")?.value === "quz-PE"'), 'preferencia offline tras reinicio')
  await has('Los textos siguen en español')
  await saveShot('f055-language-offline')
  console.log('F05.4 Chromium: API real, cuota, GPS compartido, exclusión, cruce, recuperación y revisión.')
}
