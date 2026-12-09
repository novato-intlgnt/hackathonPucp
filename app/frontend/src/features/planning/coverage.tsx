import { useLocale } from '../../i18n/LocaleProvider'
import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { limaDate } from '../weather/presentation'
import { weatherQueries } from '../weather/queries'
import type { Snapshot } from './contracts'
import { mocksEnabled } from '../../api/http'

export function Coverage({ snapshot, cells, hour }: { snapshot: Snapshot; cells: [number, number][]; hour?: string }) {
  const { t } = useLocale()
  const [open, setOpen] = useState(false)
  return <details onToggle={(event) => setOpen(event.currentTarget.open)}>
    <summary>{t('planning.coverage.celdasIntersectadas')}</summary>
    {open && <CellMap snapshot={snapshot} cells={cells} hour={hour} />}
  </details>
}

function CellMap({ snapshot, cells, hour }: { snapshot: Snapshot; cells: [number, number][]; hour?: string }) {
  const { t } = useLocale()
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
    <p>{cells.length}{' '}{t('planning.coverage.celdasDeInterseccionGeometricaLa')}</p>
    {query.isPending && <p role="status">{t('planning.coverage.cargandoLosLimitesDeLa')}</p>}
    {(query.isError || (query.isSuccess && !aligned)) && <p role="alert">{t('planning.coverage.noSePudieronVerificarLos')}</p>}
    {aligned && lat && lon && <svg className="plan-grid-map" role="img" aria-label={t('planning.coverage.huellaDeLaGrillaCon')}
      viewBox={`0 0 ${lon[columns] - lon[0]} ${lat[rows] - lat[0]}`}>
      {cells.filter(([row, column]) => row >= 0 && row < rows && column >= 0 && column < columns).map(([row, column]) =>
        <rect opacity={hour && !mask?.[row]?.[column] ? .4 : 1} key={row + '/' + column} x={lon[column] - lon[0]} y={lat[rows] - lat[row + 1]}
          width={lon[column + 1] - lon[column]} height={lat[row + 1] - lat[row]} />)}
    </svg>}
    {aligned && hour && <p>{t('planning.coverage.mascaraP02ALas')}{' '}{limaDate(hour, true)}. {valid}{' '}{t('planning.coverage.de')}{' '}{cells.length}{' '}{t('planning.coverage.celdasConDatosEnEste')}</p>}
    <p>{t('planning.coverage.grillaP02Wgs84NorteArriba')}{' '}{snapshot.grid.resolution_km}{' '}{t('planning.coverage.kmNominales')}</p>
  </>
}
