import { useQuery } from '@tanstack/react-query'

import { meetingsApi } from '../../api/meetingsApi'
import { queryKeys } from '../../app/queryClient'
import { useCurrentName } from '../identity/personContext'

export function useMeeting(meetingId: number) {
  const name = useCurrentName()
  return useQuery({
    queryKey: queryKeys.meeting(name, meetingId),
    queryFn: ({ signal }) => meetingsApi.get(meetingId, signal),
  })
}
