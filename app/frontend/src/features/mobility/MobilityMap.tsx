import { useEffect } from 'react'
import { latLng, latLngBounds } from 'leaflet'
import { Circle, CircleMarker, MapContainer, Polyline, useMap, ZoomControl } from 'react-leaflet'
import { mapPoint, type Position } from './position'
import 'leaflet/dist/leaflet.css'

export type MapTarget = { coordinates: Position['coordinates'][]; accuracy?: number }

function Fit({ target }: { target?: MapTarget }) {
  const map = useMap()
  useEffect(() => {
    if (!target?.coordinates.length) return
    const bounds = target.accuracy === undefined
      ? latLngBounds(target.coordinates.map(mapPoint))
      : latLng(mapPoint(target.coordinates[0])).toBounds(Math.min(40_000_000, Math.max(20, 2 * target.accuracy)))
    map.fitBounds(bounds, { padding: [24, 24], maxZoom: 18, animate: false })
  }, [map, target])
  return null
}

export default function MobilityMap({ point, segments, target }: {
  point?: Position
  segments: Position['coordinates'][][]
  target?: MapTarget
}) {
  return <div className="herd-map" role="group" aria-label="Mapa del dispositivo y del recorrido, sin mapa base">
    <MapContainer center={[0, 0]} zoom={2} scrollWheelZoom={false} zoomAnimation={false} fadeAnimation={false}
      attributionControl={false} zoomControl={false}>
      <Fit target={target} />
      <ZoomControl zoomInTitle="Acercar mapa" zoomOutTitle="Alejar mapa" />
      {segments.map((line, i) => line.length === 1
        ? <CircleMarker key={i} center={mapPoint(line[0])} radius={4} pathOptions={{ color: '#173f35' }} />
        : <Polyline key={i} positions={line.map(mapPoint)} pathOptions={{ color: '#173f35' }} />)}
      {point && <>
        <Circle center={mapPoint(point.coordinates)} radius={point.accuracy} pathOptions={{ color: '#946021', fillOpacity: .16 }} />
        <CircleMarker center={mapPoint(point.coordinates)} radius={5} pathOptions={{ color: '#173f35', fillOpacity: 1 }} />
      </>}
    </MapContainer>
  </div>
}
