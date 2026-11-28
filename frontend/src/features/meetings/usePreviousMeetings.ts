import { useQuery } from '@tanstack/react-query'

import { meetingsApi } from '../../api/meetingsApi'
import { queryKeys } from '../../app/queryClient'
import { todayIso } from '../../lib/date'
import { useCurrentName } from '../identity/personContext'

export function usePreviousMeetings() {
  const name = useCurrentName()
  // "Today" is the date on this device (spec assumption).
  const before = todayIso()
  return useQuery({
    queryKey: queryKeys.previousMeetings(name, before),
    queryFn: ({ signal }) => meetingsApi.listPrevious(before, signal),
  })
}
