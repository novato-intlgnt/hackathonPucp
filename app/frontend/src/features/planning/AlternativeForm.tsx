import { limaDate } from '../weather/presentation'
import { Constraints } from './criteria'
import { windowTicks, type Draft } from './draft'
import { HerdChoice, TerritoryChoice } from './references'

export function AlternativeForm({ value, change, hours }: { value: Draft; change: (value: Draft) => void; hours: string[] }) {
  const ticks = windowTicks(value.from, value.to)
  const missing = ticks.filter((tick) => !hours.includes(tick))
  return <>
    <div className="plan-fields">
      <HerdChoice value={value.herd} change={(herd) => change({ ...value, herd })} />
      <TerritoryChoice collection="zones" value={value.zone} change={(zone) => change({ ...value, zone })} />
      <TerritoryChoice collection="routes" value={value.route} herd={value.herd?.id} zone={value.zone?.id}
        change={(route) => change({ ...value, route })} />
    </div>
    <fieldset className="plan-window"><legend>Ventana histórica · hora de Perú</legend>
      <div className="plan-fields">
        <label>Fecha y hora de inicio<select required value={value.from} onChange={(event) => change({ ...value, from: event.target.value })}>
          <option value="">Elige el inicio</option>
          {hours.map((hour) => <option key={hour} value={hour}>{limaDate(hour, true)}</option>)}
        </select></label>
        <label>Fecha y hora de fin<select required value={value.to} onChange={(event) => change({ ...value, to: event.target.value })}>
          <option value="">Elige el fin</option>
          {hours.map((hour) => <option key={hour} value={hour}>{limaDate(hour, true)}</option>)}
        </select></label>
      </div>
      <div aria-live="polite">{ticks.length > 0
        ? <><p>{ticks.length} instantes esperados cada tres horas. {missing.length} ausentes del catálogo.</p>
          {missing.length > 0 && <p>Faltan {missing.map((hour) => limaDate(hour, true)).join(' · ')}. Puedes evaluar esta ventana parcial.</p>}</>
        : value.from && value.to ? <p>El fin debe ser igual o posterior al inicio, con hasta 24 instantes.</p> : null}</div>
    </fieldset>
    <Constraints constraints={value.constraints} change={(constraints) => change({ ...value, constraints })} />
  </>
}
