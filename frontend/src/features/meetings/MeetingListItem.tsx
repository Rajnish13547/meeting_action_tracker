import { Link } from 'react-router'

import type { MeetingSummary } from '../../api/types'
import { personColor } from '../../lib/avatarColor'
import { formatLongDate, parseIsoDate } from '../../lib/date'
import { taskCountLabel } from '../../lib/taskCount'
import styles from './meetings.module.css'

export function MeetingListItem({ meeting }: { meeting: MeetingSummary }) {
  return (
    <li>
      <Link to={`/meetings/${meeting.id}`} className={styles.listRow}>
        <span
          className={`${styles.dayIcon} ${styles[personColor(meeting.createdBy.name)]}`}
          aria-hidden="true"
        >
          {parseIsoDate(meeting.date)?.day}
        </span>
        <span className={styles.listText}>
          <span className={styles.listTitle}>{meeting.title}</span>
          <span className={styles.listDate}>{formatLongDate(meeting.date)}</span>
        </span>
        <span className={styles.listCount}>{taskCountLabel(meeting.taskCount)}</span>
      </Link>
    </li>
  )
}
