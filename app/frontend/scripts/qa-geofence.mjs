import assert from 'node:assert/strict'

export async function verifyGeofence({ send, run, navigate, button, until, saveShot, connect, base }) {
  const includes = (text, target) => run('document.body.innerText.includes(' + JSON.stringify(text) + ')', target)
  const has = text => until(() => includes(text), text)
  const route = '/rebano/pasturas'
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
  await until(() => run('Boolean(navigator.serviceWorker.controller)'), 'control PWA')
  assert.equal(await run('window.gpsStarts'), 0)
  const offline = enabled => send('Network.emulateNetworkConditions', {
    offline: enabled, latency: 0, downloadThroughput: -1, uploadThroughput: -1,
  })
  await run('document.querySelector(".herd-panel[aria-labelledby=geofence-heading] summary").click()')
  await until(() => run('Boolean(document.querySelector("[aria-labelledby=geofence-heading] .leaflet-container"))'), 'Leaflet de geocerca')
  await run('document.querySelector("[aria-labelledby=geofence-heading]").scrollIntoView()')
  await run("[...document.querySelectorAll('[aria-labelledby=geofence-heading] button')].find(button => button.textContent === 'Relieve 3D').click()")
  await until(() => run('Boolean(document.querySelector("[aria-labelledby=geofence-heading] .terrain-canvas canvas")) || document.querySelector("[aria-labelledby=geofence-heading]").innerText.includes("Relieve no disponible")'), 'adaptador 3D')
  if (await run('Boolean(document.querySelector("[aria-labelledby=geofence-heading] .terrain-canvas canvas"))')) {
    await saveShot('f054-terrain-mobile')
    await run('document.querySelector("[aria-labelledby=geofence-heading] canvas").dispatchEvent(new Event("webglcontextlost", { cancelable: true }))')
    await until(() => run('document.querySelector("[aria-labelledby=geofence-heading]").innerText.includes("Relieve no disponible")'), 'retorno 2D de geocerca')
  }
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
  await has('Último estado territorial confirmado')
  await run('document.querySelector("summary").click()')
  await until(() => run('Boolean(document.querySelector(".leaflet-container"))'), 'mapa Leaflet offline')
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
  await navigate(route)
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
  console.log('F05.4 Chromium: API real, cuota, GPS compartido, exclusión, cruce, recuperación y revisión.')
}
