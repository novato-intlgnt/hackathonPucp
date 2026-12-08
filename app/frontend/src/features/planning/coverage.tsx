import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { limaDate } from '../weather/presentation'
import { weatherQueries } from '../weather/queries'
import type { Snapshot } from './contracts'
import { mocksEnabled } from '../../api/http'

export function Coverage({ snapshot, cells, hour }: { snapshot: Snapshot; cells: [number, number][]; hour?: string }) {
  const [open, setOpen] = useState(false)
  return <details onToggle={(event) => setOpen(event.currentTarget.open)}>
    <summary>Celdas intersectadas</summary>
    {open && <CellMap snapshot={snapshot} cells={cells} hour={hour} />}
  </details>
}

function CellMap({ snapshot, cells, hour }: { snapshot: Snapshot; cells: [number, number][]; hour?: string }) {
  const query = useQuery(weatherQueries.grid(snapshot.forecast_id, {
    bbox: snapshot.grid.bbox, valid_at: hour ?? snapshot.valid_times[0], variables: ['T'],
  }, mocksEnabled ? 'planning' : undefined))
  const shape = query.data?.shape
  const lat = query.data?.lat_edges
  const lon = query.data?.lon_edges
  const [rows, columns] = snapshot.grid.shape
  const aligned = shape?.[0] === rows && shape?.[1] === columns && lat?.length === rows + 1 && lon?.length === columns + 1
  const mask = query.data?.mask
  const valid = cells.filter(([row, column]) => mask?.[row]?.[column]).length
  return <>
    <p>{cells.length} celdas de intersección geométrica. La disponibilidad de muestras varía por instante.</p>
    {query.isPending && <p role="status">Cargando los límites de la grilla…</p>}
    {(query.isError || (query.isSuccess && !aligned)) && <p role="alert">No se pudieron verificar los límites de la grilla. El resumen de cobertura sigue disponible.</p>}
    {aligned && lat && lon && <svg className="plan-grid-map" role="img" aria-label="Huella de la grilla con celdas intersectadas, norte arriba"
      viewBox={`0 0 ${lon[columns] - lon[0]} ${lat[rows] - lat[0]}`}>
      {cells.filter(([row, column]) => row >= 0 && row < rows && column >= 0 && column < columns).map(([row, column]) =>
        <rect opacity={hour && !mask?.[row]?.[column] ? .4 : 1} key={row + '/' + column} x={lon[column] - lon[0]} y={lat[rows] - lat[row + 1]}
          width={lon[column + 1] - lon[column]} height={lat[row + 1] - lat[row]} />)}
    </svg>}
    {aligned && hour && <p>Máscara P02 a las {limaDate(hour, true)}. {valid} de {cells.length} celdas con datos en este instante.</p>}
    <p>Grilla P02 · WGS84 · norte arriba · {snapshot.grid.resolution_km} km nominales</p>
  </>
}
