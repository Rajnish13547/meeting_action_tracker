import {
  DndContext,
  KeyboardSensor,
  MouseSensor,
  TouchSensor,
  useSensor,
  useSensors,
  type Announcements,
} from '@dnd-kit/core'

import type { MyTask } from '../../api/types'
import { isTaskStatus, STATUS_LABELS, TASK_STATUSES } from '../tasks/taskStatus'
import type { StatusChange } from '../tasks/useChangeTaskStatus'
import styles from './myTasks.module.css'
import { resolveDrop } from './resolveDrop'
import { StatusColumn } from './StatusColumn'
import { TaskCard } from './TaskCard'

interface KanbanBoardProps {
  tasks: MyTask[]
  saving: Set<number>
  onChange: (change: StatusChange) => void
}

function announcements(tasks: MyTask[]): Announcements {
  const title = (id: unknown) => tasks.find((task) => task.id === id)?.title ?? 'the task'
  const column = (id: unknown) => (isTaskStatus(id) ? STATUS_LABELS[id] : 'no column')
  return {
    onDragStart: ({ active }) => `Picked up ${title(active.id)}.`,
    onDragOver: ({ active, over }) => `${title(active.id)} is over ${column(over?.id)}.`,
    onDragEnd: ({ active, over }) => `Dropped ${title(active.id)} on ${column(over?.id)}.`,
    onDragCancel: ({ active }) => `Stopped dragging ${title(active.id)}.`,
  }
}

export function KanbanBoard({ tasks, saving, onChange }: KanbanBoardProps) {
  const sensors = useSensors(
    // A small movement starts a mouse drag, so that a click still opens the meeting.
    useSensor(MouseSensor, { activationConstraint: { distance: 8 } }),
    // A short press starts a touch drag, so that swiping still scrolls the page.
    useSensor(TouchSensor, { activationConstraint: { delay: 200, tolerance: 8 } }),
    useSensor(KeyboardSensor),
  )

  return (
    <DndContext
      sensors={sensors}
      accessibility={{ announcements: announcements(tasks) }}
      onDragEnd={({ active, over }) => {
        const change = resolveDrop(active.id, over?.id, tasks)
        if (change) onChange(change)
      }}
    >
      <div className={styles.board}>
        {TASK_STATUSES.map((status) => {
          const inColumn = tasks.filter((task) => task.status === status)
          return (
            <StatusColumn key={status} status={status} count={inColumn.length}>
              {inColumn.map((task) => (
                <TaskCard
                  key={task.id}
                  task={task}
                  saving={saving.has(task.id)}
                  onStatusChange={(next) => onChange({ taskId: task.id, status: next })}
                />
              ))}
            </StatusColumn>
          )
        })}
      </div>
    </DndContext>
  )
}
