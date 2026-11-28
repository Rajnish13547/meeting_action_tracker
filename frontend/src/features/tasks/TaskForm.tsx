import { useId, useState, type FormEvent } from 'react'

import { ApiError, isStaleDataError, saveFailureMessage } from '../../api/errors'
import type { Person, Task, TaskCreate } from '../../api/types'
import { TASK_TITLE_MAX_LENGTH } from '../../lib/limits'
import styles from './tasks.module.css'

interface TaskFormProps {
  attendees: Person[]
  /** The task being edited; omitted when adding. */
  task?: Task
  pending: boolean
  error: unknown
  onSubmit: (values: TaskCreate) => void
  onCancel: () => void
}

interface Missing {
  title?: string
  assignee?: string
}

export function TaskForm({ attendees, task, pending, error, onSubmit, onCancel }: TaskFormProps) {
  const [title, setTitle] = useState(task?.title ?? '')
  const [assignee, setAssignee] = useState(task ? String(task.assignee.id) : '')
  const [missing, setMissing] = useState<Missing>({})
  const id = useId()

  const serverError = error instanceof ApiError ? error : null
  const titleError = missing.title ?? serverError?.fieldMessage('title')
  const assigneeError = missing.assignee ?? serverError?.fieldMessage('assigneeId')
  const generalError =
    error && !isStaleDataError(error) && !titleError && !assigneeError
      ? saveFailureMessage(error)
      : null

  function submit(event: FormEvent) {
    event.preventDefault()
    if (pending) return
    const problems: Missing = {}
    if (!title.trim()) problems.title = 'A title is required.'
    if (!assignee) problems.assignee = 'Choose a person.'
    setMissing(problems)
    if (problems.title || problems.assignee) return
    onSubmit({ title, assigneeId: Number(assignee) })
  }

  return (
    <form
      className={styles.form}
      onSubmit={submit}
      noValidate
      aria-label={task ? `Edit ${task.title}` : 'New task'}
    >
      <div className={`field ${styles.titleField}`}>
        <label htmlFor={`${id}-title`}>Task title</label>
        <input
          id={`${id}-title`}
          className="input"
          value={title}
          maxLength={TASK_TITLE_MAX_LENGTH}
          placeholder="e.g. Prepare presentation"
          autoFocus
          aria-invalid={titleError ? true : undefined}
          aria-describedby={titleError ? `${id}-title-error` : undefined}
          onChange={(event) => setTitle(event.target.value)}
        />
        {titleError && (
          <p id={`${id}-title-error`} className="field-error">
            {titleError}
          </p>
        )}
      </div>
      <div className={`field ${styles.assigneeField}`}>
        <label htmlFor={`${id}-assignee`}>Assign to</label>
        <select
          id={`${id}-assignee`}
          className="input"
          value={assignee}
          aria-invalid={assigneeError ? true : undefined}
          aria-describedby={assigneeError ? `${id}-assignee-error` : undefined}
          onChange={(event) => setAssignee(event.target.value)}
        >
          <option value="">Choose a person</option>
          {attendees.map((attendee) => (
            <option key={attendee.id} value={attendee.id}>
              {attendee.name}
            </option>
          ))}
        </select>
        {assigneeError && (
          <p id={`${id}-assignee-error`} className="field-error">
            {assigneeError}
          </p>
        )}
      </div>
      <div className={styles.formActions}>
        <button type="submit" className="btn btn-primary" disabled={pending}>
          {task ? 'Save' : 'Add Task'}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
      {generalError && (
        <p className={`field-error ${styles.formError}`} role="alert">
          {generalError}
        </p>
      )}
    </form>
  )
}
