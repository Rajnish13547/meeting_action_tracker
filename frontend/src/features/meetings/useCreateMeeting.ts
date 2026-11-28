import { useMutation, useQueryClient } from '@tanstack/react-query'

import { meetingsApi } from '../../api/meetingsApi'
import type { MeetingCreate } from '../../api/types'
import { queryKeys } from '../../app/queryClient'
import { useCurrentName } from '../identity/personContext'

export function useCreateMeeting() {
  const name = useCurrentName()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (meeting: MeetingCreate) => meetingsApi.create(meeting),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.all(name) })
    },
  })
}
