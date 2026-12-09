import { useLocale } from '../../i18n/LocaleProvider'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import type { FeatureCollection } from 'geojson'
import type { TerrainMapProps } from './TerrainMap'

export function TerrainSurface({ features, target, children }: {
  features: FeatureCollection
  target?: TerrainMapProps['target']
  children: ReactNode
}) {
  const { t } = useLocale()
  const [Map, setMap] = useState<React.ComponentType<TerrainMapProps>>()
  const [enabled, setEnabled] = useState(false)
  const [loading, setLoading] = useState(false)
  const [failed, setFailed] = useState(false)
  const attempt = useRef(0)
  useEffect(() => () => { attempt.current += 1 }, [])

  function fallback() {
    attempt.current += 1
    setEnabled(false)
    setLoading(false)
    setFailed(true)
  }

  async function showTerrain() {
    const current = ++attempt.current
    setLoading(true)
    setFailed(false)
    try {
      const { default: TerrainMap } = await import('./TerrainMap')
      if (current !== attempt.current) return
      setMap(() => TerrainMap)
      setEnabled(true)
      setLoading(false)
    } catch {
      if (current === attempt.current) fallback()
    }
  }

  return <>
    <div className="terrain-controls" role="group" aria-label={t('terrain.terrainSurface.vistaCartografica')}>
      <button type="button" className="button" aria-pressed={!enabled} onClick={() => {
        attempt.current += 1
        setLoading(false)
        setEnabled(false)
      }}>{t('terrain.terrainSurface.mapa2d')}</button>
      <button type="button" className="button" aria-pressed={enabled} aria-disabled={loading || enabled}
        onClick={() => { if (!loading && !enabled) void showTerrain() }}>{t('terrain.terrainSurface.relieve3d')}</button>
    </div>
    {loading && <p role="status">{t('terrain.terrainSurface.cargandoRelieve')}</p>}
    {failed && <p role="status">{t('terrain.terrainSurface.relieveNoDisponibleMostrandoEl')}</p>}
    <div hidden={enabled}>{children}</div>
    {enabled && Map && <Map features={features} target={target} fallback={fallback} />}
  </>
}
