import assert from 'node:assert/strict'

export async function verifyMobility({ send, run, navigate, button, until, saveShot, base, relay, connect, keepStateChangingLanguage, restartObservedBrowser, restartObservedDomain, preserveV2 }) {
  // Synthetic observations never resolve a physical device position.
  const provider = `(() => {
    let listener, rejectWatch;
    window.requestCount = 0;
    window.watcherCount = 0;
    window.pointError = 1;
    window.makeFix = (index, accuracy = 12, age = 0) => ({
      timestamp: Date.now() - age,
      coords: { latitude: ${process.env.I04_OBSERVED === '1' ? -13.5 : -17}, longitude: ${process.env.I04_OBSERVED === '1' ? -71.59 : -70} + index * .0001, accuracy, altitude: null,
        altitudeAccuracy: null, speed: null, heading: null }
    });
    window.emitFix = (index, age = 0) => listener?.(makeFix(index, 12, age));
    window.failWatch = code => rejectWatch?.({ code });
    Object.defineProperty(navigator, 'geolocation', { value: {
      getCurrentPosition(ok, fail) {
        window.requestCount++;
        window.completePoint = () => window.pointError ? fail({ code: window.pointError }) :
          ok(makeFix(0, window.pointAccuracy, window.pointAge ?? 0));
      },
      watchPosition(ok, fail) {
        if (listener) throw Error('Watch duplicado');
        window.watcherCount++;
        listener = ok;
        rejectWatch = fail;
        return window.watcherCount;
      },
      clearWatch() { listener = undefined; rejectWatch = undefined },
    } })
  })()`
  await send('Page.enable')
  await send('Network.emulateNetworkConditions', { offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0 })
  await send('Page.addScriptToEvaluateOnNewDocument', { source: provider, runImmediately: true })
  const open = async () => {
    const token = await run('performance.timeOrigin')
    await navigate('/rebano/recorridos?gps-qa=' + token)
    await until(() => run('performance.timeOrigin !== ' + token + ' && Boolean(document.querySelector("#mobility-heading"))'), 'Recorridos')
    await run('document.querySelector("#mobility-heading").scrollIntoView()')
    assert.equal(await run('window.requestCount + window.watcherCount'), 0)
    assert.equal(await run('navigator.onLine'), false)
  }
  const visible = text => until(() => run('document.body.innerText.includes(' + JSON.stringify(text) + ')'), text)
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 950, deviceScaleFactor: 1, mobile: false })
  await open()
  await button('Mi ubicación')
  await visible('Buscando la ubicación')
  await saveShot('gps-solicitud')
  await run('window.completePoint()')
  await visible('Permiso denegado')
  await saveShot('gps-denegado')
  await run('window.pointError = 3')
  await button('Mi ubicación')
  await run('window.completePoint()')
  await visible('Se agotó el tiempo')
  await run('window.pointError = 0; window.pointAccuracy = 160; window.pointAge = 35_000')
  await button('Mi ubicación')
  await run('window.completePoint()')
  await visible('Posición antigua')
  await run('window.pointAge = 0')
  await button('Mi ubicación')
  await run('window.completePoint()')
  await visible('Precisión insuficiente')
  await saveShot('gps-incertidumbre')
  await run('window.pointAccuracy = 12')
  await button('Mi ubicación')
  await run('window.completePoint()')
  await visible('Radio de precisión estimado: 12 m')
  await until(() => run('Boolean(document.querySelector(".leaflet-container"))'), 'mapa local')
  assert.equal(await run('document.querySelectorAll(".leaflet-tile").length'), 0)
  await until(() => run('document.querySelector(".leaflet-overlay-pane path")?.getBoundingClientRect().width > 15'), 'círculo de precisión visible')
  assert.ok(await run('document.querySelector(".leaflet-control-zoom-in").getBoundingClientRect().height >= 44'))
  await saveShot('gps-posicion-sin-teselas')
  await button('Iniciar recorrido')
  await until(() => run('window.watcherCount === 1'), 'adquisición activa')
  await run(process.env.I04_OBSERVED === '1' ? 'emitFix(0, 4800)' : 'emitFix(0, 6000)')
  await visible('1 punto')
  if (process.env.I04_OBSERVED === '1') await new Promise(resolve => setTimeout(resolve, 250))
  await run('emitFix(1)')
  await visible('2 puntos · 1 tramo')
  await run(`(() => {
    window.f055GpsMap = document.querySelector('.leaflet-container')
    document.querySelector('.language-disclosure').open = true
    const quick = document.querySelector('#quick-language')
    quick.value = 'quz-PE'
    quick.dispatchEvent(new Event('change', { bubbles: true }))
  })()`)
  await visible('Los textos siguen en español')
  assert.equal(await run('window.watcherCount'), 1)
  assert.equal(await run('window.f055GpsMap === document.querySelector(".leaflet-container")'), true)
  await visible('2 puntos · 1 tramo')
  await run(`(() => {
    const quick = document.querySelector('#quick-language')
    quick.value = 'es-PE'
    quick.dispatchEvent(new Event('change', { bubbles: true }))
    document.querySelector('.language-disclosure').open = false
  })()`)
  await saveShot('gps-activo')
  await button('Pausar')
  await visible('En pausa')
  await saveShot('gps-pausa')
  await run('emitFix(9)')
  assert.ok(await run('document.body.innerText.includes("2 puntos")'))
  await button('Reanudar')
  await until(() => run('window.watcherCount === 2'), 'reanudación')
  await run('emitFix(2)')
  await visible('3 puntos · 2 tramos')
  // A new document must recover locally with no watcher until explicit consent.
  await run(`window.addEventListener('pagehide', event => event.stopImmediatePropagation(), { capture: true })`)
  await open()
  await visible('Interrumpido')
  await saveShot('gps-interrumpido')
  const started = performance.now()
  await run('[...document.querySelectorAll("button.herd-row")].find(button => button.textContent.includes("Interrumpido")).click()')
  await visible('3 puntos · 2 tramos')
  console.log('Recuperación de recorrido, incluido DOM (ms):', Math.round(performance.now() - started))
  await saveShot('gps-recuperacion')
  await button('Reanudar')
  await until(() => run('window.watcherCount === 1'), 'registro recuperado')
  await run(`window.originalAdd = IDBObjectStore.prototype.add;
    IDBObjectStore.prototype.add = function (...args) {
      if (this.name === 'mobility') throw new DOMException('Cuota sintética', 'QuotaExceededError');
      return originalAdd.apply(this, args);
    };
    emitFix(3)`)
  await visible('Falta espacio local')
  await visible('3 puntos · 2 tramos')
  await saveShot('gps-cuota')
  await run('IDBObjectStore.prototype.add = originalAdd')
  await button('Finalizar y revisar')
  await visible('Finalizado para revisar')
  await saveShot('gps-finalizado')
  await button('Guardar recorrido local')
  await visible('Guardado en este dispositivo')
  for (const [label, width, height] of [['movil', 390, 844], ['horizontal', 844, 390], ['tablet', 820, 1000]]) {
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: true })
    await run('document.querySelector("#mobility-heading").scrollIntoView()')
    assert.ok(await run('document.documentElement.scrollWidth <= innerWidth'))
    await saveShot('gps-' + label)
  }
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
  for (const size of [125, 200]) {
    await run(`document.documentElement.style.fontSize = "${size}%";
      document.querySelector("#mobility-heading").scrollIntoView()`)
    assert.ok(await run('document.documentElement.scrollWidth <= innerWidth'))
    await saveShot('gps-texto-' + size)
  }
  if (process.env.I04_OBSERVED === '1') {
    await send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 })
    await button('Preparar sincronización…')
    await until(() => run(`(() => {
      const consent = document.querySelector('section[aria-label="Sincronización del recorrido observado"] input[type=checkbox]');
      if (!consent) return false;
      consent.click();
      return true;
    })()`), 'consentimiento')
    await button('Guardar intención de envío')
    await visible('Preparado para enviar')
    const collection = base + '/domain-api/v1/observed-routes'
    const before = await fetch(collection).then(reply => reply.json())
    const readIntent = `new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real')
      opening.onerror = () => reject(opening.error)
      opening.onsuccess = () => {
        const db = opening.result
        const read = db.transaction('outbox').objectStore('outbox').getAll()
        read.onsuccess = () => { db.close(); resolve(read.result.find(op => op.id.startsWith('observed:'))) }
      }
    })`
    const intent = await run(readIntent)
    send = await restartObservedBrowser()
    await navigate('/rebano/recorridos?i04=reload')
    await until(() => run('caches.keys().then(keys => keys.some(key => key.endsWith("-observed")))'), 'activación del nuevo trabajador')
    assert.deepEqual(await run(readIntent), intent)
    assert.deepEqual(await fetch(collection).then(reply => reply.json()), before)
    const openSaved = () => until(() => run(`(() => {
      const saved = [...document.querySelectorAll('button.herd-row')].find(button => button.textContent.includes('Guardado en este dispositivo'));
      if (!saved) return false;
      saved.click();
      return true;
    })()`), 'recuperar intención')
    await openSaved()
    await visible('Preparado para enviar')
    await button('Eliminar recorrido…')
    await button('Confirmar eliminación')
    await visible('Cancela la preparación antes de eliminar')
    await button('Conservar recorrido')
    const { targetId } = await send('Target.createTarget', { url: base + '/rebano/recorridos?i04=tab' })
    const otherTab = await connect(targetId)
    await until(() => run('document.body.innerText.includes("Recorridos está abierto en otra pestaña")', otherTab), 'lock de movilidad entre pestañas')
    assert.equal(await run('Array.from(document.querySelectorAll("button")).some(button => button.textContent === "Enviar al servidor")', otherTab), false)
    await send('Target.closeTarget', { targetId })
    await run(`window.actualFetch = window.fetch;
      window.fetch = async (...args) => {
        if (args[1]?.method === 'POST' && String(args[0]).includes('/observed-routes')) {
          window.gzipBody = args[1].body;
          window.uploadEncoding = args[1].headers.get('Content-Encoding');
        }
        const reply = await actualFetch(...args);
        if (reply.status === 200 && args[1]?.method === 'POST' && String(args[0]).includes('/observed-routes')) {
          window.retryReceipt = await reply.clone().json();
        }
        return reply;
      }`)
    relay.fault('upload')
    await button('Enviar al servidor')
    await visible('Respuesta incierta').catch(async error => {
      console.error(await run('document.querySelector(".mobility-panel")?.innerText'));
      throw error;
    })
    assert.deepEqual(await fetch(collection).then(reply => reply.json()), before)
    await button('Eliminar recorrido…')
    await button('Confirmar eliminación')
    await visible('Concilia el envío antes de eliminar')
    await button('Conservar recorrido')
    await new Promise(resolve => setTimeout(resolve, 2000))
    relay.fault('receipt')
    await button('Reintentar y recuperar recibo')
    await visible('Respuesta incierta')
    await until(() => relay.receipt(), 'recibo retenido por el relay')
    await saveShot('i04-respuesta-incierta')
    const initial = relay.receipt()
    assert.match(initial.sha256, /^[a-f0-9]{64}$/)
    await keepStateChangingLanguage(`document.querySelector('section[aria-label="Sincronización del recorrido observado"]').innerText`)
    const remote = await fetch(base + '/domain-api/v1/observed-routes').then(reply => reply.json())
    assert.equal(remote.sessions.filter(session => session.id === initial.id).length, 1)
    await restartObservedDomain()
    relay.fault(undefined)
    await new Promise(resolve => setTimeout(resolve, 4200))
    await button('Reintentar y recuperar recibo')
    await visible('Confirmado por el servidor').catch(async error => {
      console.error(await run('document.querySelector(".mobility-panel")?.innerText'));
      throw error;
    })
    assert.deepEqual(await run('window.retryReceipt'), initial)
    assert.equal(await run('window.uploadEncoding'), 'gzip')
    const identity = await run(`(async () => {
      const raw = await new Response(gzipBody.stream().pipeThrough(new DecompressionStream('gzip'))).blob();
      const reply = await actualFetch('/domain-api/v1/observed-routes', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: raw,
      });
      return { status: reply.status, receipt: await reply.json() };
    })()`)
    assert.deepEqual(identity, { status: 200, receipt: initial })
    await saveShot('i04-confirmado')
    await button('Volver a recorridos locales')
    await button('Consultar servidor')
    await until(() => run(`(() => {
      const row = document.querySelector('section[aria-label="Recorridos observados en el servidor"] .herd-row');
      if (!row) return false;
      row.click();
      return true;
    })()`), 'detalle remoto')
    await until(() => run('document.querySelectorAll(".leaflet-overlay-pane path").length >= 2'), 'tramos remotos')
    await keepStateChangingLanguage(`[...document.querySelectorAll('.leaflet-overlay-pane path')].map(path => path.getAttribute('d'))`)
    await saveShot('i04-recuperado-2d')
    if (process.env.I04_TERRAIN === '1') {
      await button('Relieve 3D')
      await until(() => run('document.querySelector(".terrain-canvas")?.parentElement.getAttribute("aria-busy") === "false"'), 'relieve 3D remoto')
      await saveShot('i04-recuperado-3d-movil')
      await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 950, deviceScaleFactor: 1, mobile: false })
      await saveShot('i04-recuperado-3d-escritorio')
      await button('Mapa 2D')
    }
    await button('Eliminar del servidor…')
    await run(`window.fetch = async (...args) => {
      const reply = await actualFetch(...args);
      if (reply.ok && args[1]?.method === 'DELETE' && String(args[0]).includes('/observed-routes'))
        throw new TypeError('Respuesta DELETE descartada');
      return reply;
    }`)
    await button('Confirmar eliminación del servidor')
    await visible('Falta confirmar la eliminación')
    await navigate('/rebano/recorridos?i04=delete-reload')
    await button('Reintentar eliminación')
    await visible('Eliminado del servidor')
    const long = await run(`(async () => {
      window.actualFetch = window.fetch;
      const start = Date.UTC(2026, 11, 8, 14);
      const utc = offset => new Date(start + offset).toISOString();
      const id = crypto.randomUUID();
      const points = Array.from({ length: 6000 }, (_, i) => ({
        id: crypto.randomUUID(), acquired_at: utc(1000 + i * 5000),
        received_at: utc(1500 + i * 5000), accuracy: 10,
        coordinates: [-71.61 + i * .000004, -13.5 + Math.sin(i / 50) * .0003]
      }));
      const segments = [points.slice(0, 499), points.slice(499, 500), points.slice(500)]
        .map(positions => ({ id: positions[0].id, positions }));
      const serialStart = performance.now();
      const raw = JSON.stringify({ id, schema_version: 1, quality_version: 1,
        source: 'device_geolocation', consent: true, started_at: utc(0), ended_at: utc(30000001), segments });
      const serialMs = performance.now() - serialStart;
      const hashStart = performance.now();
      const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(raw));
      const hashMs = performance.now() - hashStart;
      const gzipStart = performance.now();
      const zip = await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('gzip'))).blob();
      const gzipMs = performance.now() - gzipStart;
      const sendStart = performance.now();
      const reply = await fetch('/domain-api/v1/observed-routes', {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Content-Encoding': 'gzip' }, body: zip
      });
      if (reply.status !== 201) throw new Error(await reply.text());
      const confirmed = await reply.json();
      const sha256 = Array.from(new Uint8Array(hash), byte => byte.toString(16).padStart(2, '0')).join('');
      if (confirmed.sha256 !== sha256) throw new Error('La huella de la sesión extensa difiere');
      window.longFixture = { id, raw, expected: segments.flatMap(segment =>
        segment.positions.map(point => [segment.id, point.id])) };
      window.pages = [];
      window.fetch = async (...args) => {
        const result = await actualFetch(...args);
        if (String(args[0]).includes('/observed-routes/' + id + '?') && result.ok)
          pages.push(await result.clone().json());
        return result;
      };
      return { id, serialMs, hashMs, gzipMs, bodyBytes: zip.size, httpMs: performance.now() - sendStart };
    })()`)
    assert.ok(long.id)
    console.log('Preparación de ruta extensa en Chromium:', long)
    await button('Consultar servidor')
    const openLong = () => until(() => run(`(() => {
      const row = [...document.querySelectorAll('section[aria-label="Recorridos observados en el servidor"] .herd-row')]
        .find(button => button.textContent.includes('6000 puntos'));
      if (!row) return false;
      window.detailStart = performance.now();
      row.click();
      return true;
    })()`), 'sesión de 6.000 posiciones')
    await run(`window.cancelProbe = true;
      window.recordingFetch = window.fetch;
      window.fetch = (...args) => {
        if (!cancelProbe || !String(args[0]).includes('/observed-routes/' + longFixture.id + '?'))
          return recordingFetch(...args);
        cancelProbe = false;
        window.detailStarted = true;
        return new Promise((_, reject) => args[1].signal.addEventListener('abort', () => {
          window.detailAborted = true;
          reject(args[1].signal.reason);
        }, { once: true }));
      }`)
    await openLong()
    await until(() => run('window.detailStarted'), 'consulta extensa en vuelo')
    await openSaved()
    await until(() => run('window.detailAborted'), 'abort de consulta al salir del visor')
    await button('Volver a recorridos locales')
    await button('Consultar servidor')
    await openLong()
    await until(() => run('pages.length === 12 && document.querySelectorAll(".leaflet-overlay-pane path").length === 3'), '12 páginas y tres tramos')
    const longCheck = await run(`({
      exact: JSON.stringify(pages.flatMap(page => page.positions.map(point => [point.segment_id, point.id]))) === JSON.stringify(longFixture.expected),
      sizes: pages.map(page => page.positions.length),
      elapsed: performance.now() - detailStart,
      heap: performance.memory?.usedJSHeapSize
    })`)
    assert.equal(longCheck.exact, true)
    assert.deepEqual(longCheck.sizes, Array(12).fill(500))
    console.log('Ruta extensa de Chromium [ms y heap B]:', longCheck.elapsed, longCheck.heap)
    await saveShot('i04-extenso-2d')
    if (process.env.I04_TERRAIN === '1') {
      await button('Relieve 3D')
      await until(() => run('document.querySelector(".terrain-canvas")?.parentElement.getAttribute("aria-busy") === "false"'), 'relieve extenso')
      await saveShot('i04-extenso-3d')
    }
    await button('Eliminar del servidor…')
    await button('Confirmar eliminación del servidor')
    await visible('Eliminado del servidor')
    assert.equal(await run(`actualFetch('/domain-api/v1/observed-routes', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: longFixture.raw
    }).then(reply => reply.status)`), 409)
    await openSaved()
  }
  await button('Eliminar recorrido…')
  await button('Confirmar eliminación')
  await visible('Recorrido local eliminado')
  const records = await run(`new Promise((resolve, reject) => {
    const opening = indexedDB.open('pastoreo-real');
    opening.onerror = () => reject(opening.error);
    opening.onsuccess = () => {
      const db = opening.result;
      const count = db.transaction('mobility').objectStore('mobility').count();
      count.onsuccess = () => { db.close(); resolve({ version: db.version, count: count.result }) };
    };
  })`)
  assert.deepEqual(records, { version: 4, count: 0 })
  if (preserveV2) {
    const preserved = await run(`new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real');
      opening.onerror = () => reject(opening.error);
      opening.onsuccess = () => {
        const db = opening.result;
        const tx = db.transaction(['drafts', 'outbox']);
        const draft = tx.objectStore('drafts').get('gps-migration-fixture');
        const operation = tx.objectStore('outbox').get('gps-receipt-fixture');
        tx.oncomplete = () => { db.close(); resolve([draft.result, operation.result]) };
        tx.onabort = () => reject(tx.error);
      };
    })`)
    assert.deepEqual(preserved, [{ slot: 'gps-migration-fixture' }, { id: 'gps-receipt-fixture', state: 'confirmed',
      body: '{"fixture":true}', receipt: { id: 'gps-receipt-fixture', confirmedAt: 123 } }])
  }
  const benchmarks = await run(`(async () => {
    const db = await new Promise((resolve, reject) => {
      const opening = indexedDB.open('pastoreo-real');
      opening.onsuccess = () => resolve(opening.result);
      opening.onerror = () => reject(opening.error);
    });
    const transaction = (mode, action) => new Promise((resolve, reject) => {
      const tx = db.transaction('mobility', mode);
      const request = action(tx.objectStore('mobility'));
      tx.oncomplete = () => resolve(request?.result);
      tx.onabort = () => reject(tx.error);
    });
    const results = [];
    const round = value => Math.round(value * 10) / 10;
    for (const size of [360, 2880, 5760, 6000]) {
      const sessionId = crypto.randomUUID();
      const range = IDBKeyRange.bound([sessionId, 0], [sessionId, Infinity]);
      const row = { schema: 1, sessionId, acquiredAt: 0, startedAt: Date.now(), changedAt: Date.now(),
        finishedAt: Date.now(), pausedMs: 0, state: 'saved', segment: 0 };
      const points = Array.from({ length: size }, (_, i) => {
        const acquiredAt = row.startedAt + 5000 * i;
        return { schema: 1, sessionId, id: crypto.randomUUID(), source: 'device_geolocation',
          coordinates: [-70 + i * .000002, -17], acquiredAt, receivedAt: acquiredAt + 20, accuracy: 12,
          altitude: null, altitudeAccuracy: null, speed: null, heading: null, quality: 'usable', segment: 0 };
      });
      const startSingle = performance.now();
      for (const sample of points.slice(0, 10)) await transaction('readwrite', store => store.add(sample));
      const singleMs = round((performance.now() - startSingle) / 10);
      const startBatch = performance.now();
      await transaction('readwrite', store => {
        store.add(row);
        for (const sample of points.slice(10)) store.add(sample);
      });
      const batchMs = round(performance.now() - startBatch);
      const startRead = performance.now();
      const restored = await transaction('readonly', store => store.getAll(range));
      const readMs = round(performance.now() - startRead);
      if (restored.length !== size + 1) throw Error('Puntos de prueba incompletos');
      const bytes = value => new TextEncoder().encode(JSON.stringify(value)).byteLength;
      results.push({ size, rowsJsonBytes: bytes(restored), geometryJsonBytes: bytes({ type: 'MultiLineString',
        coordinates: [points.map(point => point.coordinates)] }), singleMs, batchMs, readMs });
      await transaction('readwrite', store => store.delete(range));
    }
    db.close();
    return results;
  })()`)
  console.log('Tamaños y tiempos en Chromium de escritorio (muestras sintéticas):', benchmarks)
  assert.ok(await run('location.origin === ' + JSON.stringify(base)))
  console.log('Movilidad sintética offline: permiso, timeout, calidad, pausa, recuperación, cuota y borrado.')
}
