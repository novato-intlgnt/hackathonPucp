import { useLocale } from '../../i18n/LocaleProvider'
import { useEffect, useRef, useState } from 'react'
import { Map, LngLatBounds, setWorkerCount, setWorkerUrl, type LngLatBoundsLike, type GeoJSONSource } from 'maplibre-gl'
import type { FeatureCollection, Position } from 'geojson'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import 'maplibre-gl/dist/maplibre-gl.css'

setWorkerUrl(workerUrl)
setWorkerCount(1)

const extent: [number, number, number, number] = [-71.630859375, -13.539200668930816, -71.54296875, -13.453737213419249]
const pilot = LngLatBounds.convert(extent as LngLatBoundsLike)
const data = '/terrain-pilot'

export type TerrainMapProps = {
  features: FeatureCollection
  target?: Position[]
  fallback: () => void
}

export default function TerrainMap({ features, target, fallback }: TerrainMapProps) {
  const { t } = useLocale()
  const title = t('terrain.terrainMap.relieveTerritorialDelPiloto')
  const [ready, setReady] = useState(false)
  const container = useRef<HTMLDivElement>(null)
  const map = useRef<Map | null>(null)
  const latestTarget = useRef(target)
  latestTarget.current = target
  const latest = useRef(features)
  latest.current = features
  const fail = useRef(fallback)
  fail.current = fallback

  useEffect(() => {
    const controller = new AbortController()
    let instance: Map | undefined

    async function start() {
      try {
        const manifest = await fetch(data + '/manifest.json', { signal: controller.signal })
        if (!manifest.ok) throw new Error('Relieve ausente')
        const metadata = await manifest.json()
        if (controller.signal.aborted) return
        if (metadata.product !== 'GLO-30' || typeof metadata.attribution !== 'string') throw new Error('Relieve inválido')
        instance = new Map({
          container: container.current!,
          center: pilot.getCenter(),
          zoom: 13,
          minZoom: 12,
          maxZoom: 17,
          pitch: 50,
          maxBounds: pilot,
          scrollZoom: false,
          fadeDuration: 0,
          attributionControl: false,
          style: {
            version: 8,
            sources: {
              elevation: { type: 'raster-dem', tiles: [location.origin + data + '/{z}/{x}/{y}.png'],
                encoding: 'terrarium', tileSize: 256, bounds: extent, minzoom: 13, maxzoom: 13 },
              relief: { type: 'raster-dem', tiles: [location.origin + data + '/{z}/{x}/{y}.png'],
                encoding: 'terrarium', tileSize: 256, bounds: extent, minzoom: 13, maxzoom: 13 },
              traces: { type: 'geojson', data: latest.current },
            },
            terrain: { source: 'elevation', exaggeration: 1 },
            layers: [
              { id: 'background', type: 'background', paint: { 'background-color': '#e6e8d4' } },
              { id: 'relief', type: 'hillshade', source: 'relief', paint: { 'hillshade-shadow-color': '#2f4438' } },
              { id: 'pastures', type: 'fill', source: 'traces', filter: ['==', '$type', 'Polygon'], paint: { 'fill-color': ['case', ['has', 'accuracy'], '#946021', '#173f35'], 'fill-opacity': .24 } },
              { id: 'traces', type: 'line', source: 'traces', filter: ['!=', '$type', 'Point'], paint: { 'line-color': ['case', ['has', 'accuracy'], '#946021', '#173f35'], 'line-width': 3 } },
              { id: 'points', type: 'circle', source: 'traces', filter: ['==', '$type', 'Point'],
                paint: { 'circle-color': '#173f35', 'circle-radius': ['case', ['has', 'crossing'], 9, 5],
                  'circle-opacity': ['case', ['has', 'crossing'], 0, 1],
                  'circle-stroke-color': ['case', ['has', 'crossing'], '#946021', '#fff'],
                  'circle-stroke-width': ['case', ['has', 'crossing'], 3, 1] } },
            ],
          },
        })
        map.current = instance
        instance.on('error', () => fail.current())
        instance.once('idle', () => setReady(true))
        instance.on('webglcontextlost', () => fail.current())
        instance.on('load', () => {
          instance?.getSource<GeoJSONSource>('traces')?.setData(latest.current)
          center(latestTarget.current)
        })
      } catch {
        if (!controller.signal.aborted) fail.current()
      }
    }

    void start()
    return () => {
      controller.abort()
      map.current = null
      instance?.remove()
    }
  }, [])

  useEffect(() => {
    map.current?.getSource<GeoJSONSource>('traces')?.setData(features)
  }, [features])

  useEffect(() => {
    if (ready) map.current?.getCanvas().setAttribute('aria-label', title)
  }, [ready, title])

  function center(selection = target) {
    const positions = selection?.filter(([lng, lat]) => pilot.contains([lng, lat]))
    if (!positions?.length) {
      map.current?.jumpTo({ center: pilot.getCenter(), zoom: 13, pitch: 50, bearing: 0 })
      return
    }
    const bounds = new LngLatBounds()
    for (const [lng, lat] of positions) bounds.extend([lng, lat])
    map.current?.fitBounds(bounds, { padding: 32, maxZoom: 16, duration: 0 })
  }

  useEffect(() => { if (target?.length) center() }, [target])

  const outside = target?.some(([lng, lat]) => !pilot.contains([lng, lat]))
  return <>
    <div className="herd-map" role="group" aria-label={title} aria-busy={!ready}>
      <div className="terrain-canvas" ref={container} />
    </div>
    {outside && <p>{t('terrain.terrainMap.parteDeLaSeleccionQueda')}</p>}
    <div className="terrain-controls" role="group" aria-label={t('terrain.terrainMap.controlesDelRelieve')}>
      <button type="button" className="button" onClick={() => map.current?.zoomIn({ duration: 0 })}>{t('terrain.terrainMap.acercar')}</button>
      <button type="button" className="button" onClick={() => map.current?.zoomOut({ duration: 0 })}>{t('terrain.terrainMap.alejar')}</button>
      <button type="button" className="button" onClick={() => map.current?.jumpTo({ bearing: map.current.getBearing() + 30 })}>{t('terrain.terrainMap.girar')}</button>
      <button type="button" className="button" onClick={() => map.current?.jumpTo({ pitch: map.current.getPitch() ? 0 : 50 })}>{t('terrain.terrainMap.inclinar')}</button>
      <button type="button" className="button" onClick={() => map.current?.jumpTo({ bearing: 0 })}>{t('terrain.terrainMap.norte')}</button>
      <button type="button" className="button" onClick={() => center()}>{t('terrain.terrainMap.centrarRelieve')}</button>
    </div>
    <p>{t('terrain.terrainMap.altura1CopernicusDemGlo')}</p>
    <p lang="en">Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.</p>
    <p>Las organizaciones a cargo del programa Copernicus por ley o delegación no asumen responsabilidad por el uso de Copernicus WorldDEM-30.</p>
  </>
}
