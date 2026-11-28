import { Link } from 'react-router'

import type { MeetingDetail } from '../../api/types'
import { Avatar } from '../../components/Avatar'
import { formatLongDate } from '../../lib/date'
import { taskCountLabel } from '../../lib/taskCount'
import styles from './meetings.module.css'

export function MeetingHeader({ meeting }: { meeting: MeetingDetail }) {
  return (
    <>
      <Link to={`/calendar?month=${meeting.date.slice(0, 7)}`} className={styles.back}>
        ← Back to calendar
      </Link>
      <div className={`card ${styles.head}`}>
        <div className={styles.headTop}>
          <div>
            <h1 className="page-title">{meeting.title}</h1>
            <p className="page-sub">{formatLongDate(meeting.date)}</p>
            <p className={styles.creator}>Created by {meeting.createdBy.name}</p>
          </div>
          <span className={styles.countBadge}>{taskCountLabel(meeting.taskCount)}</span>
        </div>
        <ul className={styles.attendees} aria-label="Attendees">
          {meeting.attendees.map((attendee) => (
            <li key={attendee.id}>
              <Avatar name={attendee.name} size="small" />
              <span>{attendee.name}</span>
            </li>
          ))}
        </ul>
      </div>
    </>
  )
}
