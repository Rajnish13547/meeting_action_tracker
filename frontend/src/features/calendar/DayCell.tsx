import { Link } from 'react-router'

import type { MeetingSummary } from '../../api/types'
import { personColor } from '../../lib/avatarColor'
import { formatLongDate, type CalendarDay } from '../../lib/date'
import styles from './calendar.module.css'

const TITLES_PER_CELL = 2

export interface DayCellProps {
  day: CalendarDay
  isToday: boolean
  meetings: MeetingSummary[]
  narrow: boolean
  onCreate: (date: string) => void
  onShowDay: (date: string) => void
}

function countLabel(count: number): string {
  if (count === 0) return 'no meetings'
  return count === 1 ? '1 meeting' : `${count} meetings`
}

export function DayCell({ day, isToday, meetings, narrow, onCreate, onShowDay }: DayCellProps) {
  // Days of the neighbouring months only fill the grid.
  if (!day.inMonth) return <td className={styles.outside}>{day.day}</td>

  const longDate = formatLongDate(day.iso)
  const todayClass = isToday ? styles.today : ''

  if (narrow) {
    return (
      <td className={`${styles.compactCell} ${todayClass}`}>
        <button
          type="button"
          className={styles.compactButton}
          aria-label={`${longDate}, ${countLabel(meetings.length)}`}
          aria-current={isToday ? 'date' : undefined}
          onClick={() => onShowDay(day.iso)}
        >
          <span>{day.day}</span>
          {meetings.length > 0 && <span className={styles.count}>{meetings.length}</span>}
        </button>
      </td>
    )
  }

  const hidden = meetings.length - TITLES_PER_CELL

  return (
    <td
      className={`${styles.cell} ${todayClass}`}
      // Clicking empty space selects the date; the date button does the same by keyboard.
      onClick={(event) => {
        if (event.target === event.currentTarget) onCreate(day.iso)
      }}
    >
      <button
        type="button"
        className={styles.dateButton}
        aria-label={`Create meeting on ${longDate}`}
        aria-current={isToday ? 'date' : undefined}
        onClick={() => onCreate(day.iso)}
      >
        {day.day}
      </button>
      {meetings.length > 0 && (
        <ul className={styles.meetings}>
          {meetings.slice(0, TITLES_PER_CELL).map((meeting) => (
            <li key={meeting.id}>
              <Link
                to={`/meetings/${meeting.id}`}
                className={`${styles.pill} ${styles[personColor(meeting.createdBy.name)]}`}
                title={meeting.title}
              >
                {meeting.title}
              </Link>
            </li>
          ))}
        </ul>
      )}
      {hidden > 0 && (
        <button
          type="button"
          className={styles.more}
          aria-label={`Show all ${meetings.length} meetings on ${longDate}`}
          onClick={() => onShowDay(day.iso)}
        >
          +{hidden} more
        </button>
      )}
    </td>
  )
}
