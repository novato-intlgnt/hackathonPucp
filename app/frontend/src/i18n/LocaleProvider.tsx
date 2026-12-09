import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { mocksEnabled } from '../api/http'
import { documentLanguage, preference, translator, type Locale } from './runtime'

const key = `pastoreo-${mocksEnabled ? 'demo' : 'real'}:locale:v1`
const LocaleContext = createContext({ locale: 'es-PE' as Locale, setLocale: (_locale: Locale) => {} })

export function LocaleProvider({ children }: { children: ReactNode }) {
  const [locale, setLocale] = useState<Locale>(() => {
    try { return preference(localStorage.getItem(key)) }
    catch { return 'es-PE' }
  })

  useEffect(() => {
    document.documentElement.lang = documentLanguage()
    try { localStorage.setItem(key, locale) }
    catch { /* La selección sigue disponible durante esta sesión. */ }
  }, [locale])

  return <LocaleContext.Provider value={{ locale, setLocale }}>{children}</LocaleContext.Provider>
}

export function useLocale() {
  const { locale, setLocale } = useContext(LocaleContext)
  return { locale, setLocale, t: translator(locale) }
}
