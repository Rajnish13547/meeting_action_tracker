import { useId, useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router'

import { ApiError, saveFailureMessage } from '../../api/errors'
import { Dialog } from '../../components/Dialog'
import { useNotify } from '../../components/noticeContext'
import { MEETING_TITLE_MAX_LENGTH } from '../../lib/limits'
import { isAlreadyListed, tidyName } from '../../lib/names'
import { useCurrentName } from '../identity/personContext'
import { AttendeeInput } from './AttendeeInput'
import styles from './meetings.module.css'
import { useCreateMeeting } from './useCreateMeeting'

interface CreateMeetingDialogProps {
  /** "YYYY-MM-DD", or empty when no date was selected. */
  initialDate: string
  onClose: () => void
}

interface Missing {
  title?: string
  date?: string
}

function withName(names: string[], draft: string): string[] {
  const name = tidyName(draft)
  return name && !isAlreadyListed(names, name) ? [...names, name] : names
}

export function CreateMeetingDialog({ initialDate, onClose }: CreateMeetingDialogProps) {
  const currentName = useCurrentName()
  const [title, setTitle] = useState('')
  const [date, setDate] = useState(initialDate)
  const [attendees, setAttendees] = useState([currentName])
  const [draft, setDraft] = useState('')
  const [missing, setMissing] = useState<Missing>({})
  const createMeeting = useCreateMeeting()
  const notify = useNotify()
  const navigate = useNavigate()
  const id = useId()

  const serverError = createMeeting.error instanceof ApiError ? createMeeting.error : null
  const titleError = missing.title ?? serverError?.fieldMessage('title')
  const dateError = missing.date ?? serverError?.fieldMessage('date')
  const attendeeError = serverError?.fieldMessage('attendees')
  const generalError =
    createMeeting.error && !titleError && !dateError && !attendeeError
      ? saveFailureMessage(createMeeting.error)
      : null

  function addDraft() {
    setAttendees((names) => withName(names, draft))
    setDraft('')
  }

  function submit(event: FormEvent) {
    event.preventDefault()
    if (createMeeting.isPending) return

    const problems: Missing = {}
    if (!title.trim()) problems.title = 'A title is required.'
    if (!date) problems.date = 'A date is required.'
    setMissing(problems)
    if (problems.title || problems.date) return

    // A name still in the box is included, so nobody is left out by forgetting to press Add.
    const finalAttendees = withName(attendees, draft)
    setAttendees(finalAttendees)
    setDraft('')

    createMeeting.mutate(
      { title, date, attendees: finalAttendees },
      {
        onSuccess: (meeting) => {
          notify('Meeting created.')
          onClose()
          navigate(`/meetings/${meeting.id}`)
        },
      },
    )
  }

  return (
    <Dialog title="Create Meeting" onClose={onClose}>
      <form className={styles.form} onSubmit={submit} noValidate>
        <div className="field">
          <label htmlFor={`${id}-title`}>Meeting title</label>
          <input
            id={`${id}-title`}
            className="input"
            value={title}
            maxLength={MEETING_TITLE_MAX_LENGTH}
            placeholder="e.g. Project Discussion"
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
        <div className="field">
          <label htmlFor={`${id}-date`}>Date</label>
          <input
            id={`${id}-date`}
            className="input"
            type="date"
            min="0001-01-01"
            max="9999-12-31"
            value={date}
            aria-invalid={dateError ? true : undefined}
            aria-describedby={dateError ? `${id}-date-error` : undefined}
            onChange={(event) => setDate(event.target.value)}
          />
          {dateError && (
            <p id={`${id}-date-error`} className="field-error">
              {dateError}
            </p>
          )}
        </div>
        <AttendeeInput
          names={attendees}
          draft={draft}
          error={attendeeError}
          onDraftChange={setDraft}
          onAdd={addDraft}
          onRemove={(removed) => setAttendees((names) => names.filter((name) => name !== removed))}
        />
        {generalError && (
          <p className="field-error" role="alert">
            {generalError}
          </p>
        )}
        <div className="dialog-actions">
          <button type="button" className="btn btn-ghost" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn btn-primary" disabled={createMeeting.isPending}>
            Create Meeting
          </button>
        </div>
      </form>
    </Dialog>
  )
}
