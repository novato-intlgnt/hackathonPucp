import { errorText, message } from '../../i18n/runtime'
import { queryOptions } from '@tanstack/react-query'
import { translator } from '../../i18n/runtime'
import { ApiError, domainUrl, request } from '../../api/http'
import { uuidV4 } from '../herds/domain'
import type { Evaluation, PlanRequest, SavedPlan } from './contracts'

const path = '/v1/plans'
const territoryStates = ['complete', 'partial', 'no_coverage', 'insufficient_data']
const comparisonStates = ['descriptive', 'incomparable', 'pareto']

function territoryMatches(value: Evaluation['results'][number]['territories']['zone'] | undefined) {
  return !!value && territoryStates.includes(value.status) && Array.isArray(value.cells)
    && Array.isArray(value.missing_hours) && Array.isArray(value.materialized_hours) && Array.isArray(value.by_hour)
}

function unexpected(): never {
  throw new ApiError('response', message('planning.response.evaluation'))
}

function checked(evaluation: Evaluation | undefined, id: string, snapshot?: string) {
  if (evaluation?.request?.id !== id || !evaluation.snapshot?.forecast_id
    || evaluation.snapshot.forecast_id !== evaluation.request.snapshot_id
    || (snapshot && evaluation.snapshot.forecast_id !== snapshot)
    || !Array.isArray(evaluation.snapshot.valid_times) || !Array.isArray(evaluation.snapshot.grid?.shape)
    || !Array.isArray(evaluation.snapshot.grid?.bbox) || evaluation.snapshot.mode !== 'historical'
    || !Array.isArray(evaluation.request.alternatives) || !Array.isArray(evaluation.results)
    || evaluation.results.length !== evaluation.request.alternatives.length
    || evaluation.results.some((result, index) => result?.id !== evaluation.request.alternatives[index]?.id
      || !territoryMatches(result.territories?.zone)
      || (result.territories?.route && !territoryMatches(result.territories.route))
      || !(territoryStates.includes(result.status) || result.status === 'constraint_unmet') || !Array.isArray(result.rules) || !Array.isArray(result.ticks))
    || !comparisonStates.includes(evaluation.comparison?.status) || !Array.isArray(evaluation.comparison?.criteria) || !evaluation.comparison.values
    || !evaluation.comparison.excluded || !Array.isArray(evaluation.comparison.frontier)
    || !Array.isArray(evaluation.comparison.dominates)) unexpected()
  return evaluation
}

export function receipt(plan: SavedPlan, id: string, snapshot?: string) {
  if (plan.id !== id || typeof plan.snapshot_available !== 'boolean' || !Number.isFinite(Date.parse(plan.evaluated_at))) unexpected()
  checked(plan.evaluation, id, snapshot)
  return plan
}

export async function evaluatePlan(body: PlanRequest, signal: AbortSignal, fixture?: string) {
  const evaluation = checked(await request<Evaluation>(path + '/compare', { urlFor: domainUrl, body, signal, fixture }), body.id, body.snapshot_id)
  if (evaluation.results.length !== body.alternatives.length || evaluation.results.some((result, index) => result.id !== body.alternatives[index].id)) unexpected()
  return evaluation
}

export async function savePlan(body: PlanRequest, fixture?: string) {
  return receipt(await request<SavedPlan>(path, { urlFor: domainUrl, body, fixture }), body.id, body.snapshot_id)
}

export const savedPlan = (id: string, fixture?: string) => queryOptions({
  queryKey: ['planning', 'saved', id, fixture],
  queryFn: async ({ signal }) => receipt(await request<SavedPlan>(path + '/' + id, { urlFor: domainUrl, signal, fixture }), id),
  retry: false,
})

export type PlanSummary = {
  id: string; herd_id: string; zone_id: string; evaluated_at: string
  from: string; to: string; forecast_id: string; status: Evaluation['results'][number]['status']; snapshot_available: boolean
}

export const plansKey = (herdId: string) => ['planning', 'list', herdId] as const

export const savedPlans = (herdId: string, after: string | null, fixture?: string) => queryOptions({
  queryKey: [...plansKey(herdId), after, fixture],
  queryFn: async ({ signal }) => {
    const page = await request<{ plans: PlanSummary[]; next_cursor: string | null }>(path, {
      urlFor: domainUrl, signal, fixture, query: { herd_id: herdId, limit: 20, ...(after ? { after } : {}) },
    })
    if (!Array.isArray(page?.plans) || page.plans.length > 20
      || (page.next_cursor !== null && (!uuidV4.test(page.next_cursor) || page.next_cursor !== page.plans.at(-1)?.id))
      || page.plans.some((item) => !item || item.herd_id !== herdId || !uuidV4.test(item.id)
        || !uuidV4.test(item.zone_id) || !/^[a-f0-9]{64}$/.test(item.forecast_id)
        || ![item.evaluated_at, item.from, item.to].every((time) => typeof time === 'string' && Number.isFinite(Date.parse(time)))
        || !(territoryStates.includes(item.status) || item.status === 'constraint_unmet')
        || typeof item.snapshot_available !== 'boolean')) unexpected()
    return page
  },
  enabled: uuidV4.test(herdId),
  retry: false,
})

const spanish = translator('es-PE')

export function planningError(error: unknown, t = spanish) {
  if (!(error instanceof ApiError)) return t('planning.error.interrupted')
  switch (error.code) {
    case 'snapshot_unavailable': return t('planning.error.snapshot')
    case 'evaluation_timeout': return t('planning.error.evaluationTimeout')
    case 'topology_unavailable': return t('planning.error.topology')
    case 'territory_link_conflict': return t('planning.error.territoryLink')
    case 'archived_record': return t('planning.error.archived')
    case 'id_conflict': return t('planning.error.identity')
  }
  if (error.status === 404) return t('planning.error.missing')
  if (error.status === 409) return t('planning.error.revision')
  if (error.status === 422) return t('planning.error.invalid')
  if (error.kind === 'network') return t('planning.error.network')
  if (error.kind === 'timeout') return t('planning.error.timeout')
  return errorText(error, t)
}
