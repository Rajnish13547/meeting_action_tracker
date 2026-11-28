import { useDroppable } from '@dnd-kit/core'
import { useId, type ReactNode } from 'react'

import type { TaskStatus } from '../../api/types'
import { EmptyState } from '../../components/EmptyState'
import { STATUS_LABELS } from '../tasks/taskStatus'
import styles from './myTasks.module.css'

interface StatusColumnProps {
  status: TaskStatus
  count: number
  children: ReactNode
}

/** One status column, which accepts dropped tasks. */
export function StatusColumn({ status, count, children }: StatusColumnProps) {
  const { setNodeRef, isOver } = useDroppable({ id: status })
  const headingId = useId()

  return (
    <section
      ref={setNodeRef}
      className={isOver ? styles.over : styles.column}
      aria-labelledby={headingId}
    >
      <div className={styles.columnHead}>
        <span className={`${styles.dot} ${styles[status]}`} aria-hidden="true" />
        <h2 id={headingId}>{STATUS_LABELS[status]}</h2>
        <span className={styles.count}>{count}</span>
      </div>
      {count === 0 ? (
        <EmptyState message="No tasks" />
      ) : (
        <ul className={styles.cards}>{children}</ul>
      )}
    </section>
  )
}
