import { useLocale } from '../../i18n/LocaleProvider'
import { limaDate } from '../weather/presentation'
import { Constraints } from './criteria'
import { windowTicks, type Draft } from './draft'
import { HerdChoice, TerritoryChoice } from './references'

export function AlternativeForm({ value, change, hours }: { value: Draft; change: (value: Draft) => void; hours: string[] }) {
  const { t } = useLocale()
  const ticks = windowTicks(value.from, value.to)
  const missing = ticks.filter((tick) => !hours.includes(tick))
  return <>
    <div className="plan-fields">
      <HerdChoice value={value.herd} change={(herd) => change({ ...value, herd })} />
      <TerritoryChoice collection="zones" value={value.zone} change={(zone) => change({ ...value, zone })} />
      <TerritoryChoice collection="routes" value={value.route} herd={value.herd?.id} zone={value.zone?.id}
        change={(route) => change({ ...value, route })} />
    </div>
    <fieldset className="plan-window"><legend>{t('planning.alternativeForm.ventanaHistoricaHoraDePeru')}</legend>
      <div className="plan-fields">
        <label>{t('planning.alternativeForm.fechaYHoraDeInicio')}<select required value={value.from} onChange={(event) => change({ ...value, from: event.target.value })}>
          <option value="">{t('planning.alternativeForm.eligeElInicio')}</option>
          {hours.map((hour) => <option key={hour} value={hour}>{limaDate(hour, true)}</option>)}
        </select></label>
        <label>{t('planning.alternativeForm.fechaYHoraDeFin')}<select required value={value.to} onChange={(event) => change({ ...value, to: event.target.value })}>
          <option value="">{t('planning.alternativeForm.eligeElFin')}</option>
          {hours.map((hour) => <option key={hour} value={hour}>{limaDate(hour, true)}</option>)}
        </select></label>
      </div>
      <div aria-live="polite">{ticks.length > 0
        ? <><p>{ticks.length}{' '}{t('planning.alternativeForm.instantesEsperadosCadaTresHoras')}{' '}{missing.length}{' '}{t('planning.alternativeForm.ausentesDelCatalogo')}</p>
          {missing.length > 0 && <p>{t('planning.alternativeForm.faltan')}{' '}{missing.map((hour) => limaDate(hour, true)).join(' · ')}{t('planning.alternativeForm.puedesEvaluarEstaVentanaParcial')}</p>}</>
        : value.from && value.to ? <p>{t('planning.alternativeForm.elFinDebeSerIgual')}</p> : null}</div>
    </fieldset>
    <Constraints constraints={value.constraints} change={(constraints) => change({ ...value, constraints })} />
  </>
}
