import { describe, expect, it } from 'vitest'
import { forecastFor, forecastsFor, gridFor, pointFor, routes, zones } from '../../mocks/fixtures'
import { limaDate, windDirection } from './presentation'
import { availableFrames, cellEdges, centerCoverage, gridVariables, layerColor, layerValue, leafletPosition,
  missingColor, scales, validateGrid, worldBounds } from './map-data'

const forecast = forecastFor('demo')

describe('Grilla WRF', () => {
  const grid = gridFor(forecast, worldBounds, gridVariables, 'demo')
  it('alinea centros asimétricos de sur a norte y de oeste a este', () => {
    expect(grid.shape).toEqual([70, 35])
    expect(validateGrid(grid, forecast.forecast_id, forecast.valid_from, worldBounds, gridVariables)).toBe(grid)
    expect(centerCoverage(grid)).toEqual([-77.5, -9.5, -76.565, -7.637])
    const [row, column] = [17, 26]
    const point = pointFor(forecast, [grid.lon[column], grid.lat[row]], forecast.valid_from, 'demo')
    expect(point.series[0].values?.T).toBe(grid.values.T?.[row][column])
    expect(grid.values.T?.[0][34]).toBeGreaterThan(grid.values.T![69][0]!)
    expect(cellEdges(grid.lat)[row]).toBeCloseTo(grid.lat[row] - 0.0135)
    expect(cellEdges(grid.lon)[column + 1]).toBeCloseTo(grid.lon[column] + 0.01375)
  })
  it('rechaza transposición, inversión, matrices curvilíneas y horas incorrectas', () => {
    for (const malformed of [
      { ...grid, shape: [35, 70] as [number, number] },
      { ...grid, lat: [...grid.lat].reverse() },
      { ...grid, lat: [grid.lat] as unknown as number[] },
      { ...grid, valid_at: '2024-07-02T09:00:00Z' },
      { ...grid, values: { ...grid.values, T: [] } },
    ]) expect(() => validateGrid(malformed, forecast.forecast_id, forecast.valid_from, worldBounds, gridVariables)).toThrow()
  })
  it('preserva las dos causas de ausencia y muestra valores físicos sin modificar', () => {
    const partial = gridFor(forecast, worldBounds, gridVariables, 'partial')
    expect(partial.mask[65][0]).toBe(false)
    expect(partial.mask[15][20]).toBe(true)
    expect(layerValue(partial, 'T', 15, 20)).toBeNull()
    expect(layerValue(partial, 'RH', 65, 0)).toBeNull()
    expect(layerValue(grid, 'T', 0, 0)).toBeCloseTo(8.2)
    expect(layerValue(grid, 'wind', 0, 0)).toBe(5)
    expect(layerColor('T', null)).toBe(missingColor)
    expect(layerColor('wind', 5)).toBe(scales.wind.colors[2])
    expect(layerColor('RH', 100)).toBe(scales.RH.colors.at(-1))
    expect(windDirection(0, -1)).toBe(0)
    expect(windDirection(1, 0)).toBe(270)
    expect(windDirection(0, 1)).toBe(180)
    expect(windDirection(-1, 0)).toBe(90)
    expect(windDirection(0, 0)).toBeNull()
  })
  it('conserva WGS84 GeoJSON y consulta sin extrapolar desde los límites pintados', () => {
    const zone = zones[0].geometry
    expect(zone.type).toBe('Polygon')
    expect(routes[0].geometry.coordinates[0]).toEqual([-77.5, -9.5])
    expect(leafletPosition(routes[0].geometry.coordinates[1])).toEqual([-9.473, -77.4725])
    expect(pointFor(forecast, [-77.501, -9.5], forecast.valid_from, 'demo').series[0].availability).toBe('no_coverage')
  })
  it('selecciona horas ofrecidas con huecos y cambio de fecha local', () => {
    const frames = availableFrames(forecastsFor('historical').reverse())
    expect(frames.map((frame) => frame.validAt)).toEqual([
      '2024-07-02T12:00:00Z', '2024-07-03T02:00:00Z', '2024-07-03T08:00:00Z',
    ])
    expect(limaDate(frames[1].validAt)).toMatch(/2 de julio/)
    expect(limaDate(frames[1].validAt, true)).toMatch(/2.*21:00/)
    expect(limaDate(frames[2].validAt)).toMatch(/3 de julio/)
    expect(availableFrames(forecastsFor('no-coverage'))).toEqual([])
  })
})
