import { ErrorState } from '../../components/ErrorState'
import { LoadingState } from '../../components/LoadingState'
import { useCurrentName } from '../identity/personContext'
import { useChangeTaskStatus, useSavingTaskIds } from '../tasks/useChangeTaskStatus'
import { KanbanBoard } from './KanbanBoard'
import styles from './myTasks.module.css'
import { useMyTasks } from './useMyTasks'

export function MyTasksPage() {
  const name = useCurrentName()
  const tasks = useMyTasks()
  const changeStatus = useChangeTaskStatus()
  const saving = useSavingTaskIds()

  return (
    <>
      <div className={styles.header}>
        <h1 className="page-title">My Tasks</h1>
        <p className="page-sub">Tasks assigned to {name}, across all meetings</p>
      </div>
      {tasks.isPending && <LoadingState label="Loading your tasks…" />}
      {tasks.isError && (
        <ErrorState
          message="Your tasks could not be loaded."
          onRetry={() => void tasks.refetch()}
        />
      )}
      {tasks.data && (
        <KanbanBoard
          tasks={tasks.data.items}
          saving={saving}
          onChange={(change) => changeStatus.mutate(change)}
        />
      )}
    </>
  )
}
