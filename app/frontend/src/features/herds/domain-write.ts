import { errorText } from '../../i18n/runtime'
﻿import { OutboxError, submitOperation } from '../../app/outbox'
import { translator } from '../../i18n/runtime'
import { useRef } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { ApiError, domainUrl, request } from '../../api/http'

type Payload = Record<string, unknown>
type Attempt = { path: string; body: Payload; method?: 'PUT' }
type Changes = { name?: string; archived?: true; geometry?: unknown; herd_id?: string | null; zone_id?: string | null }

export function changesFor(version: string | number, changes: Changes) {
  return { operation_id: crypto.randomUUID(), base_version: version, changes }
}

export function useDomainWrite(onSaved: (result: unknown) => void) {
  const client = useQueryClient()
  const attempt = useRef<Attempt>(undefined)
  const busy = useRef(false)
  const mutation = useMutation({
    mutationFn: ({ path, body, method }: Attempt) => {
      if (!method && path === '/v1/zones') return submitOperation({ kind: 'pasture', body })
      if (!method && path.endsWith('/records') && (body.kind === 'count' || body.kind === 'observation'))
        return submitOperation({ kind: body.kind, target: path.split('/')[3], body })
      return request(path, { body, method, urlFor: domainUrl })
    },
    retry: false, networkMode: 'always',
    async onSuccess(result) {
      // A retry can return an old receipt. Only a GET may populate the current detail.
      await client.invalidateQueries({ queryKey: ['domain'] })
      attempt.current = undefined
      onSaved(result)
    },
    onSettled() { busy.current = false },
  })
  const code = mutation.error instanceof ApiError ? mutation.error.code : undefined
  const status = mutation.error instanceof ApiError ? mutation.error.status : undefined
  const rejected = status === 409 || status === 404 || status === 422 || code === 'topology_unavailable'

  return {
    ...mutation, code, rejected,
    locked: mutation.isPending || (mutation.isError && !rejected),
    send(make: () => Attempt) {
      if (busy.current || rejected) return
      const payload = attempt.current ?? make()
      attempt.current = payload
      busy.current = true
      mutation.mutate(payload)
    },
    review() {
      attempt.current = undefined
      mutation.reset()
    },
  }
}

const spanish = translator('es-PE')

export function domainFailure(error: unknown, t = spanish) {
  if (error instanceof OutboxError) return errorText(error, t)
  if (error instanceof ApiError) {
    switch (error.code) {
      case 'revision_conflict': return t('herds.error.revision')
      case 'id_conflict': return t('herds.error.identity')
      case 'archived_record': return t('herds.error.archived')
      case 'observation_out_of_order': return t('herds.error.observationOrder')
      case 'topology_unavailable': return t('herds.error.topology')
    }
    if (error.status === 404) return t('herds.error.missing')
    if (error.status === 422) return t('herds.error.invalid')
    if (error.status === 503 || error.kind === 'network' || error.kind === 'timeout') {
      return t('herds.error.unconfirmed')
    }
  }
  return t('herds.error.generic')
}
