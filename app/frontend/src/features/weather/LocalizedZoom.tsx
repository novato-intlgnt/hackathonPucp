import { useEffect, useRef } from 'react'
import type { Control } from 'leaflet'
import { ZoomControl } from 'react-leaflet'
import { useLocale } from '../../i18n/LocaleProvider'

export function LocalizedZoom({ short = false }: { short?: boolean }) {
  const { t } = useLocale()
  const control = useRef<Control.Zoom>(null)
  const zoomIn = t(short ? 'terrain.terrainMap.acercar' : 'map.zoomIn')
  const zoomOut = t(short ? 'terrain.terrainMap.alejar' : 'map.zoomOut')

  useEffect(() => {
    const container = control.current?.getContainer()
    const update = (selector: string, title: string) => {
      const button = container?.querySelector<HTMLAnchorElement>(selector)
      if (button) {
        button.title = title
        button.setAttribute('aria-label', title)
      }
    }
    update('.leaflet-control-zoom-in', zoomIn)
    update('.leaflet-control-zoom-out', zoomOut)
  }, [zoomIn, zoomOut])

  return <ZoomControl ref={control} zoomInTitle={zoomIn} zoomOutTitle={zoomOut} />
}
