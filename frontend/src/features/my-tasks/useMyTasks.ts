import { useQuery } from '@tanstack/react-query'

import { tasksApi } from '../../api/tasksApi'
import { queryKeys } from '../../app/queryClient'
import { useCurrentName } from '../identity/personContext'

export function useMyTasks() {
  const name = useCurrentName()
  return useQuery({
    queryKey: queryKeys.myTasks(name),
    queryFn: ({ signal }) => tasksApi.listMine(signal),
  })
}
