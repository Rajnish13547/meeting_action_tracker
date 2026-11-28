import {
  useMutation,
  useMutationState,
  useQueryClient,
  type QueryClient,
} from '@tanstack/react-query'

import { saveFailureMessage } from '../../api/errors'
import { tasksApi } from '../../api/tasksApi'
import type { MeetingDetail, MyTaskList, TaskStatus } from '../../api/types'
import { queryKeys } from '../../app/queryClient'
import { useNotify } from '../../components/noticeContext'
import { useCurrentName } from '../identity/personContext'

export interface StatusChange {
  taskId: number
  status: TaskStatus
}

const MUTATION_KEY = ['task-status'] as const

/** The status currently on screen for a task. */
function shownStatus(client: QueryClient, name: string, taskId: number): TaskStatus | undefined {
  const lists = [
    ...client
      .getQueriesData<MyTaskList>({ queryKey: queryKeys.myTasks(name) })
      .map(([, data]) => data?.items),
    ...client
      .getQueriesData<MeetingDetail>({ queryKey: queryKeys.anyMeeting(name) })
      .map(([, data]) => data?.tasks),
  ]
  return lists.flatMap((tasks) => tasks ?? []).find((task) => task.id === taskId)?.status
}

/** Shows a status for one task everywhere it is loaded. */
function showStatus(client: QueryClient, name: string, { taskId, status }: StatusChange) {
  const apply = <T extends { id: number; status: TaskStatus }>(tasks: T[]) =>
    tasks.map((task) => (task.id === taskId ? { ...task, status } : task))

  client.setQueriesData<MyTaskList>(
    { queryKey: queryKeys.myTasks(name) },
    (data) => data && { ...data, items: apply(data.items) },
  )
  client.setQueriesData<MeetingDetail>(
    { queryKey: queryKeys.anyMeeting(name) },
    (data) => data && { ...data, tasks: apply(data.tasks) },
  )
}

/**
 * Shows the new status at once, saves it, and puts the old one back if saving fails.
 * Afterwards the data is reloaded, so the screen always ends up matching what is saved.
 */
export function useChangeTaskStatus() {
  const name = useCurrentName()
  const client = useQueryClient()
  const notify = useNotify()

  return useMutation({
    mutationKey: MUTATION_KEY,
    mutationFn: ({ taskId, status }: StatusChange) => tasksApi.setStatus(taskId, status),
    onMutate: async (change) => {
      await client.cancelQueries({ queryKey: queryKeys.all(name) })
      const previous = shownStatus(client, name, change.taskId)
      showStatus(client, name, change)
      return { previous }
    },
    onSuccess: () => notify('Status updated.'),
    onError: (error, change, context) => {
      // Only this task is restored, so other changes in progress are left alone.
      if (context?.previous) {
        showStatus(client, name, { taskId: change.taskId, status: context.previous })
      }
      notify(saveFailureMessage(error), 'error')
    },
    onSettled: () => client.invalidateQueries({ queryKey: queryKeys.all(name) }),
  })
}

/** Tasks whose status is being saved; their controls are disabled meanwhile. */
export function useSavingTaskIds(): Set<number> {
  const ids = useMutationState({
    filters: { mutationKey: MUTATION_KEY, status: 'pending' },
    select: (mutation) => (mutation.state.variables as StatusChange).taskId,
  })
  return new Set(ids)
}
