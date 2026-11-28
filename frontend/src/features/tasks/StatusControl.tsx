import type { TaskStatus } from '../../api/types'
import { isTaskStatus, STATUS_LABELS, TASK_STATUSES } from './taskStatus'
import styles from './tasks.module.css'

interface StatusControlProps {
  taskTitle: string
  status: TaskStatus
  saving: boolean
  onChange: (status: TaskStatus) => void
}

/** The direct way to change a status, by tap or keyboard. */
export function StatusControl({ taskTitle, status, saving, onChange }: StatusControlProps) {
  return (
    <select
      className={`${styles.statusSelect} ${styles[status]}`}
      aria-label={`Status of ${taskTitle}`}
      value={status}
      disabled={saving}
      onChange={(event) => {
        if (isTaskStatus(event.target.value)) onChange(event.target.value)
      }}
    >
      {TASK_STATUSES.map((option) => (
        <option key={option} value={option}>
          {STATUS_LABELS[option]}
        </option>
      ))}
    </select>
  )
}
