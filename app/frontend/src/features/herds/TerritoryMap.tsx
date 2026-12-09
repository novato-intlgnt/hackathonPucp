import { useLocale } from '../../i18n/LocaleProvider'
import { accuracyRing } from '../geofence/map-geometry'
import { mapPoint, type Position } from '../mobility/position'
import { TerrainSurface } from '../terrain/TerrainSurface'
import type { FeatureCollection } from 'geojson'
import { Circle, CircleMarker, GeoJSON, MapContainer, useMap } from 'react-leaflet'
import { LocalizedZoom } from '../weather/LocalizedZoom'
import { geoJSON } from 'leaflet'
import { useEffect } from 'react'
import type { parseGeometry } from './geometry'
import 'leaflet/dist/leaflet.css'

type Geometry = ReturnType<typeof parseGeometry>

function Fit({ geometry }: { geometry: Geometry }) {
  const map = useMap()
  useEffect(() => {
    map.fitBounds(geoJSON(geometry).getBounds(), { padding: [24, 24], maxZoom: 16, animate: false })
  }, [geometry, map])
  return null
}

export default function TerritoryMap({ geometry, location, eventPoint }: { geometry: Geometry; location?: Position; eventPoint?: Position }) {
  const { t } = useLocale()
  const features: FeatureCollection = { type: 'FeatureCollection', features: [{ type: 'Feature', geometry, properties: {} }] }
  if (location) {
    features.features.push({ type: 'Feature', geometry: accuracyRing(location), properties: { accuracy: true } },
      { type: 'Feature', geometry: { type: 'Point', coordinates: location.coordinates }, properties: {} })
  }
  if (eventPoint) features.features.push({
    type: 'Feature', geometry: { type: 'Point', coordinates: eventPoint.coordinates }, properties: { crossing: true },
  })
  return <TerrainSurface features={features} target={geometry.coordinates.flat(geometry.type === 'Polygon' ? 1 : 0) as [number, number][]}>
    <div role="group" aria-label={t('herds.territoryMap.vistaCartograficaDelTrazo')} className="herd-map">
    <MapContainer center={[0, 0]} zoom={2} scrollWheelZoom={false} zoomAnimation={false} fadeAnimation={false}
      attributionControl={false} zoomControl={false}>
      <GeoJSON key={JSON.stringify(geometry)} data={geometry} pathOptions={{ color: '#173f35', weight: 3, fillOpacity: .22 }} />
      <Fit geometry={geometry} />
      {location && <>
        <Circle center={mapPoint(location.coordinates)} radius={location.accuracy} pathOptions={{ color: '#946021', fillOpacity: .16 }} />
        <CircleMarker center={mapPoint(location.coordinates)} radius={5} pathOptions={{ color: '#173f35', fillOpacity: 1 }} />
      </>}
      {eventPoint && <CircleMarker center={mapPoint(eventPoint.coordinates)} radius={9}
        pathOptions={{ color: '#946021', fill: false, weight: 3 }} />}
      <LocalizedZoom />
    </MapContainer>
    </div>
  </TerrainSurface>
}
