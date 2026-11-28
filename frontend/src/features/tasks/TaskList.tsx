import { useState } from 'react'

import { isStaleDataError, saveFailureMessage } from '../../api/errors'
import type { MeetingDetail, Task } from '../../api/types'
import { ConfirmDialog } from '../../components/ConfirmDialog'
import { EmptyState } from '../../components/EmptyState'
import { TaskForm } from './TaskForm'
import { TaskRow } from './TaskRow'
import styles from './tasks.module.css'
import { useChangeTaskStatus, useSavingTaskIds } from './useChangeTaskStatus'
import { useTaskMutations } from './useTaskMutations'

/** Which form is open: none, a new task, or the task with this ID. */
type OpenForm = null | 'new' | number

export function TaskList({ meeting }: { meeting: MeetingDetail }) {
  const { create, update, remove } = useTaskMutations(meeting.id)
  const changeStatus = useChangeTaskStatus()
  const saving = useSavingTaskIds()
  const [openForm, setOpenForm] = useState<OpenForm>(null)
  const [deleting, setDeleting] = useState<Task | null>(null)
  const canManage = meeting.canManageTasks

  function open(form: OpenForm) {
    create.reset()
    update.reset()
    setOpenForm(form)
  }

  // A form is closed when the save succeeds, or when the screen turns out to be out of date.
  const closeAfter = {
    onSuccess: () => setOpenForm(null),
    onError: (error: unknown) => {
      if (isStaleDataError(error)) setOpenForm(null)
    },
  }

  return (
    <section className="card">
      <div className={styles.headRow}>
        <h2 className={styles.heading}>Tasks</h2>
        {canManage && (
          <button
            type="button"
            className="btn btn-primary"
            aria-expanded={openForm === 'new'}
            onClick={() => open(openForm === 'new' ? null : 'new')}
          >
            + Add Task
          </button>
        )}
      </div>

      {canManage && openForm === 'new' && (
        <TaskForm
          attendees={meeting.attendees}
          pending={create.isPending}
          error={create.error}
          onSubmit={(values) => create.mutate(values, closeAfter)}
          onCancel={() => open(null)}
        />
      )}

      {meeting.tasks.length === 0 ? (
        <EmptyState message="No tasks yet." />
      ) : (
        <ul className={styles.list} aria-label="Tasks">
          {meeting.tasks.map((task) =>
            canManage && openForm === task.id ? (
              <li key={task.id}>
                <TaskForm
                  task={task}
                  attendees={meeting.attendees}
                  pending={update.isPending}
                  error={update.error}
                  onSubmit={(changes) => update.mutate({ taskId: task.id, changes }, closeAfter)}
                  onCancel={() => open(null)}
                />
              </li>
            ) : (
              <TaskRow
                key={task.id}
                task={task}
                saving={saving.has(task.id)}
                onStatusChange={(status) => changeStatus.mutate({ taskId: task.id, status })}
                actions={
                  canManage
                    ? {
                        onEdit: () => open(task.id),
                        onDelete: () => {
                          remove.reset()
                          setDeleting(task)
                        },
                      }
                    : undefined
                }
              />
            ),
          )}
        </ul>
      )}

      {canManage && deleting && (
        <ConfirmDialog
          title="Delete task?"
          message={`“${deleting.title}” will be removed from this meeting.`}
          confirmLabel="Delete"
          pending={remove.isPending}
          error={
            remove.error && !isStaleDataError(remove.error)
              ? saveFailureMessage(remove.error)
              : null
          }
          onCancel={() => setDeleting(null)}
          onConfirm={() =>
            remove.mutate(deleting.id, {
              onSuccess: () => setDeleting(null),
              onError: (error) => {
                if (isStaleDataError(error)) setDeleting(null)
              },
            })
          }
        />
      )}
    </section>
  )
}
