import { layerGroup, rectangle } from 'leaflet'
import { useEffect } from 'react'
import { useMap } from 'react-leaflet'
import type { Grid } from '../../api/contracts'
import { cellEdges, layerColor, layerValue, type WeatherLayer } from './map-data'

export function WeatherLayers({ grid, variable }: { grid: Grid; variable: WeatherLayer }) {
  const map = useMap()
  useEffect(() => {
    const longitude = grid.lon_edges ?? cellEdges(grid.lon)
    const latitude = grid.lat_edges ?? cellEdges(grid.lat)
    if (!longitude.length || !latitude.length) return
    const cells = layerGroup()
    grid.lat.forEach((_, row) => grid.lon.forEach((__, column) => {
      cells.addLayer(rectangle(
        [[latitude[row], longitude[column]], [latitude[row + 1], longitude[column + 1]]],
        { interactive: false, stroke: false, fillOpacity: 0.68,
          fillColor: layerColor(variable, layerValue(grid, variable, row, column)) },
      ))
    }))
    cells.addTo(map)
    return () => { cells.remove() }
  }, [grid, map, variable])
  return null
}
