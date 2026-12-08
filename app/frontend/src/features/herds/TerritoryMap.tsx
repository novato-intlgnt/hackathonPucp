import { TerrainSurface } from '../terrain/TerrainSurface'
import type { FeatureCollection } from 'geojson'
import { GeoJSON, MapContainer, ZoomControl, useMap } from 'react-leaflet'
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

export default function TerritoryMap({ geometry }: { geometry: Geometry }) {
  const features: FeatureCollection = { type: 'FeatureCollection', features: [{ type: 'Feature', geometry, properties: {} }] }
  return <TerrainSurface features={features} target={geometry.coordinates.flat(geometry.type === 'Polygon' ? 1 : 0) as [number, number][]}>
    <div role="group" aria-label="Vista cartográfica del trazo" className="herd-map">
    <MapContainer center={[0, 0]} zoom={2} scrollWheelZoom={false} zoomAnimation={false} fadeAnimation={false}
      attributionControl={false} zoomControl={false}>
      <GeoJSON key={JSON.stringify(geometry)} data={geometry} pathOptions={{ color: '#173f35', weight: 3, fillOpacity: .22 }} />
      <Fit geometry={geometry} />
      <ZoomControl zoomInTitle="Acercar mapa" zoomOutTitle="Alejar mapa" />
    </MapContainer>
    </div>
  </TerrainSurface>
}
