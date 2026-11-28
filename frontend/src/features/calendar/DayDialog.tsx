import { Link } from 'react-router'

import type { MeetingSummary } from '../../api/types'
import { Dialog } from '../../components/Dialog'
import { EmptyState } from '../../components/EmptyState'
import { personColor } from '../../lib/avatarColor'
import { formatLongDate } from '../../lib/date'
import styles from './calendar.module.css'

interface DayDialogProps {
  date: string
  meetings: MeetingSummary[]
  onCreate: () => void
  onClose: () => void
}

/** Every meeting on one date, plus creating another. */
export function DayDialog({ date, meetings, onCreate, onClose }: DayDialogProps) {
  return (
    <Dialog title={formatLongDate(date)} onClose={onClose}>
      {meetings.length === 0 ? (
        <EmptyState message="No meetings on this date." />
      ) : (
        <ul className={styles.dayList}>
          {meetings.map((meeting) => (
            <li key={meeting.id}>
              <Link
                to={`/meetings/${meeting.id}`}
                className={`${styles.dayLink} ${styles[personColor(meeting.createdBy.name)]}`}
              >
                {meeting.title}
              </Link>
            </li>
          ))}
        </ul>
      )}
      <div className="dialog-actions">
        <button type="button" className="btn btn-ghost" onClick={onClose}>
          Close
        </button>
        <button type="button" className="btn btn-primary" onClick={onCreate}>
          Create meeting
        </button>
      </div>
    </Dialog>
  )
}
