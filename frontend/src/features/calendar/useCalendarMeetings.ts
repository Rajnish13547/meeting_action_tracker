import { useQuery } from '@tanstack/react-query'

import { meetingsApi } from '../../api/meetingsApi'
import { queryKeys } from '../../app/queryClient'
import { monthRange, type YearMonth } from '../../lib/date'
import { useCurrentName } from '../identity/personContext'

export function useCalendarMeetings(month: YearMonth) {
  const name = useCurrentName()
  const { from, to } = monthRange(month)
  return useQuery({
    queryKey: queryKeys.meetings(name, from, to),
    queryFn: ({ signal }) => meetingsApi.list(from, to, signal),
  })
}
