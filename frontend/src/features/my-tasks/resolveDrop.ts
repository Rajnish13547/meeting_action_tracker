import type { MyTask } from '../../api/types'
import { isTaskStatus } from '../tasks/taskStatus'
import type { StatusChange } from '../tasks/useChangeTaskStatus'

/**
 * What a drop means. Nothing happens outside a column, on the task's own column, or for a task
 * the person may not change.
 */
export function resolveDrop(
  taskId: unknown,
  columnId: unknown,
  tasks: readonly MyTask[],
): StatusChange | null {
  const task = tasks.find((candidate) => candidate.id === taskId)
  if (!task || !task.canChangeStatus || !isTaskStatus(columnId) || task.status === columnId) {
    return null
  }
  return { taskId: task.id, status: columnId }
}
