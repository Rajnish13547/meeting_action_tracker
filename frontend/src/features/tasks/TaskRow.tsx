import type { Task, TaskStatus } from '../../api/types'
import { StatusControl } from './StatusControl'
import { STATUS_LABELS } from './taskStatus'
import styles from './tasks.module.css'

interface TaskRowProps {
  task: Task
  /** The status is being saved. */
  saving: boolean
  onStatusChange: (status: TaskStatus) => void
  /** Present only for the meeting creator. */
  actions?: { onEdit: () => void; onDelete: () => void } | undefined
}

export function TaskRow({ task, saving, onStatusChange, actions }: TaskRowProps) {
  return (
    <li className={styles.row}>
      <div className={styles.text}>
        <span className={styles.title}>{task.title}</span>
        <span className={styles.assignee}>Assigned to {task.assignee.name}</span>
      </div>
      <div className={styles.controls}>
        {task.canChangeStatus ? (
          <StatusControl
            taskTitle={task.title}
            status={task.status}
            saving={saving}
            onChange={onStatusChange}
          />
        ) : (
          <span className={`${styles.status} ${styles[task.status]}`}>
            {STATUS_LABELS[task.status]}
          </span>
        )}
        {actions && (
          <>
            <button
              type="button"
              className="btn btn-ghost"
              aria-label={`Edit ${task.title}`}
              disabled={saving}
              onClick={actions.onEdit}
            >
              Edit
            </button>
            <button
              type="button"
              className="btn btn-ghost"
              aria-label={`Delete ${task.title}`}
              disabled={saving}
              onClick={actions.onDelete}
            >
              Delete
            </button>
          </>
        )}
      </div>
    </li>
  )
}
