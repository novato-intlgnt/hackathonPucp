import { message } from '../../i18n/runtime'
import { useQuery } from '@tanstack/react-query'
import { domainUrl, request } from '../../api/http'

export type Herd = {
  id: string
  name: string
  head_count: number | null
  version: number
  created_at: string
  updated_at: string
  archived_at: string | null
}

export type HerdCreate = Pick<Herd, 'id' | 'name' | 'head_count'>
export type HerdPage = { herds: Herd[]; next_cursor: string | null }
export type Draft = { name: string; count: string }

export const uuidV4 = /^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/
export const maxCount = 2_147_483_647

export function validName(name: string) {
  const length = [...name.trim()].length
  return length >= 1 && length <= 120 && !/[^\S ]|\p{C}|(?! )\p{Z}/u.test(name)
}

export function validateDraft({ name, count }: Draft) {
  return {
    name: validName(name) ? undefined : message('herds.validation.name'),
    count: count === '' || (/^\d+$/.test(count) && Number(count) <= maxCount)
      ? undefined : message('herds.validation.count'),
  }
}

export function registration(draft: Draft, previous?: HerdCreate, makeId: () => string = () => crypto.randomUUID()): HerdCreate {
  const name = draft.name.trim()
  const head_count = draft.count === '' ? null : Number(draft.count)
  return previous?.name === name && previous.head_count === head_count
    ? previous : { id: makeId(), name, head_count }
}

export const herdKey = ['domain', 'herds'] as const
export const herdListKey = [...herdKey, 'list'] as const
export const herdDetailKey = (id: string) => [...herdKey, 'detail', id] as const

export function useHerds(after: string | null, fixture: string) {
  return useQuery({
    queryKey: [...herdListKey, fixture, after],
    queryFn: ({ signal }) => request<HerdPage>('/v1/herds', {
      urlFor: domainUrl, signal, fixture, query: { limit: 20, ...(after ? { after } : {}) },
    }),
  })
}

export function useHerd(id: string, fixture: string) {
  return useQuery({
    queryKey: [...herdDetailKey(id), fixture],
    queryFn: ({ signal }) => request<Herd>('/v1/herds/' + id, { urlFor: domainUrl, signal, fixture }),
    enabled: uuidV4.test(id),
  })
}

export function createHerd(body: HerdCreate, fixture: string) {
  return request<Herd>('/v1/herds', { urlFor: domainUrl, body, fixture })
}
