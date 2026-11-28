import { useDraggable } from '@dnd-kit/core'
import { CSS } from '@dnd-kit/utilities'
import { Link, useNavigate } from 'react-router'

import type { MyTask, TaskStatus } from '../../api/types'
import { formatLongDate } from '../../lib/date'
import { StatusControl } from '../tasks/StatusControl'
import styles from './myTasks.module.css'

interface TaskCardProps {
  task: MyTask
  saving: boolean
  onStatusChange: (status: TaskStatus) => void
}

export function TaskCard({ task, saving, onStatusChange }: TaskCardProps) {
  const navigate = useNavigate()
  const meetingAddress = `/meetings/${task.meetingId}`
  const { attributes, listeners, setNodeRef, setActivatorNodeRef, transform, isDragging } =
    useDraggable({ id: task.id, disabled: saving })

  return (
    <li
      ref={setNodeRef}
      className={isDragging ? styles.dragging : styles.card}
      style={{ transform: CSS.Translate.toString(transform) }}
      // Selecting the card itself opens the meeting; its controls keep their own behaviour.
      onClick={(event) => {
        if (!(event.target as Element).closest('a, button, select')) navigate(meetingAddress)
      }}
    >
      <button
        type="button"
        ref={setActivatorNodeRef}
        className={styles.handle}
        {...attributes}
        {...listeners}
        aria-label={`Drag ${task.title}`}
        disabled={saving}
      >
        ⠿
      </button>
      <Link to={meetingAddress} className={styles.link}>
        <span className={styles.title}>{task.title}</span>
        <span className={styles.meeting}>
          {task.meetingTitle} · {formatLongDate(task.meetingDate)}
        </span>
      </Link>
      <div className={styles.control}>
        <StatusControl
          taskTitle={task.title}
          status={task.status}
          saving={saving}
          onChange={onStatusChange}
        />
      </div>
    </li>
  )
}
