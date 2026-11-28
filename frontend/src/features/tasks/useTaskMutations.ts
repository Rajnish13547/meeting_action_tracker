import { useMutation, useQueryClient } from '@tanstack/react-query'

import { isStaleDataError, saveFailureMessage } from '../../api/errors'
import { tasksApi } from '../../api/tasksApi'
import type { TaskCreate, TaskUpdate } from '../../api/types'
import { queryKeys } from '../../app/queryClient'
import { useNotify } from '../../components/noticeContext'
import { useCurrentName } from '../identity/personContext'

/** The creator's changes to a meeting's tasks. */
export function useTaskMutations(meetingId: number) {
  const name = useCurrentName()
  const queryClient = useQueryClient()
  const notify = useNotify()

  const reload = () => queryClient.invalidateQueries({ queryKey: queryKeys.all(name) })

  const saved = (message: string) => async () => {
    await reload()
    notify(message)
  }

  const failed = async (error: unknown) => {
    // Other failures are shown next to the input, which is kept for another try.
    if (isStaleDataError(error)) {
      notify(saveFailureMessage(error), 'error')
      await reload()
    }
  }

  return {
    create: useMutation({
      mutationFn: (task: TaskCreate) => tasksApi.create(meetingId, task),
      onSuccess: saved('Task added.'),
      onError: failed,
    }),
    update: useMutation({
      mutationFn: ({ taskId, changes }: { taskId: number; changes: TaskUpdate }) =>
        tasksApi.update(taskId, changes),
      onSuccess: saved('Task updated.'),
      onError: failed,
    }),
    remove: useMutation({
      mutationFn: (taskId: number) => tasksApi.remove(taskId),
      onSuccess: saved('Task deleted.'),
      onError: failed,
    }),
  }
}
