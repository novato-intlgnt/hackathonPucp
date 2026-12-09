import { useLocale } from '../../i18n/LocaleProvider'
import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { CircleMarker, GeoJSON, MapContainer, TileLayer, useMapEvents } from 'react-leaflet'
import { LocalizedZoom } from './LocalizedZoom'
import type { Map as LeafletMap } from 'leaflet'
import type { GeoJsonObject } from 'geojson'
import type { Bbox, LonLat } from '../../api/contracts'
import { leafletPosition } from './map-data'
import 'leaflet/dist/leaflet.css'
import './weather-map.css'

function MapInteraction({ onSelect }: { onSelect: (point: LonLat) => void }) {
  useMapEvents({ click: ({ latlng }) => onSelect([latlng.wrap().lng, latlng.lat]) })
  return null
}

function fitCoverage(map: LeafletMap, [west, south, east, north]: Bbox) {
  map.fitBounds([[south, west], [north, east]], { padding: [24, 24], maxZoom: 12, animate: false })
}

export function GeoMap({ center, bounds, selected, onSelect, geometry, markers, children, showTiles = true }: {
  center: LonLat; bounds?: Bbox; selected?: LonLat; onSelect?: (point: LonLat) => void; showTiles?: boolean
  geometry?: GeoJsonObject; markers?: { id: string; point: LonLat }[]; children?: ReactNode
}) {
  const { t } = useLocale()
  const [map, setMap] = useState<LeafletMap | null>(null)
  const [tilesFailed, setTilesFailed] = useState(false)
  const fitted = useRef<LeafletMap | null>(null)
  useEffect(() => {
    if (map && bounds && fitted.current !== map) {
      fitCoverage(map, bounds)
      fitted.current = map
    }
  }, [map, bounds])
  const tiles = useMemo(() => ({
    tileerror: () => setTilesFailed(true),
    loading: () => setTilesFailed(false),
  }), [])
  return <>
    <div className="map-frame" role="region" aria-label={t('weather.geoMap.mapaInteractivo')}>
      <MapContainer ref={setMap} center={leafletPosition(center)} zoom={8} minZoom={3} preferCanvas
        scrollWheelZoom={false} zoomControl={false} zoomAnimation={false} fadeAnimation={false} markerZoomAnimation={false}>
        <LocalizedZoom short />
        {showTiles && <TileLayer url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" maxNativeZoom={19} noWrap
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' eventHandlers={tiles} />}
        {onSelect && <MapInteraction onSelect={onSelect} />}
        {children}
        {geometry && <GeoJSON key={JSON.stringify(geometry)} data={geometry} />}
        {markers?.map(({ id, point }) => <CircleMarker key={id} center={leafletPosition(point)} radius={6} />)}
        {selected && <CircleMarker center={leafletPosition(selected)} radius={7} interactive={false}
          pathOptions={{ color: '#173f35', fillColor: '#fffef9', fillOpacity: 1, weight: 3 }} />}
      </MapContainer>
    </div>
    <div className="map-actions">
      <button className="button" disabled={!bounds || !map}
        onClick={() => { if (map && bounds) fitCoverage(map, bounds) }}>{t('weather.geoMap.ajustarACobertura')}</button>
      {tilesFailed && <p role="status">{t('weather.geoMap.algunasTeselasDelMapaBase')}</p>}
      {!showTiles && <p>{t('weather.geoMap.copiaHistoricaSinMapaBase')}</p>}
    </div>
  </>
}
