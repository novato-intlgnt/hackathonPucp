import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
/** @returns {import("vite").Plugin} */

export function pwaBuild() {
  return {
    name: 'pastoreo-pwa',
    apply: 'build',
    configResolved(config) {
      if (config.base !== '/') throw new Error('El shell offline requiere base /')
    },
    generateBundle: {
      order: 'post',
      handler(_, bundle) {
        const publicFiles = ['manifest.webmanifest', 'pastoreo.svg', 'pastoreo-192.png', 'pastoreo-512.png']
        const urls = ['index.html', ...Object.keys(bundle).filter((name) => name.startsWith('assets/') && !/^assets\/(TerrainMap|maplibre-gl-worker)-/.test(name)), ...publicFiles]
        const hash = createHash('sha256')
        for (const name of urls) {
          const file = bundle[name]
          hash.update(name).update(file ? (file.type === 'chunk' ? file.code : file.source) : readFileSync(new URL(`./public/${name}`, import.meta.url)))
        }
        const worker = readFileSync(new URL('./pwa-worker.js', import.meta.url), 'utf8')
        const version = hash.update(worker).digest('hex')
        this.emitFile({
          type: 'asset',
          fileName: 'pastoreo-worker.js',
          source: `const VERSION = ${JSON.stringify(version)};\nconst ASSETS = ${JSON.stringify(urls.map((url) => '/' + url))};\n${worker}`,
        })
      },
    },
  }
}
