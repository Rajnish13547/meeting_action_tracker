import type { MeetingSummary } from '../../api/types'
import type { CalendarDay } from '../../lib/date'
import styles from './calendar.module.css'
import { DayCell } from './DayCell'

const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

interface MonthGridProps {
  title: string
  weeks: CalendarDay[][]
  today: string
  meetingsByDate: Map<string, MeetingSummary[]>
  narrow: boolean
  onCreate: (date: string) => void
  onShowDay: (date: string) => void
}

export function MonthGrid({ title, weeks, today, meetingsByDate, ...cellProps }: MonthGridProps) {
  return (
    <table className={styles.grid}>
      <caption className="visually-hidden">Meetings in {title}</caption>
      <thead>
        <tr>
          {WEEKDAYS.map((weekday) => (
            <th key={weekday} scope="col" abbr={weekday}>
              {weekday.slice(0, 3)}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {weeks.map((week) => (
          <tr key={week[0]?.iso}>
            {week.map((day) => (
              <DayCell
                key={day.iso}
                day={day}
                isToday={day.iso === today}
                meetings={meetingsByDate.get(day.iso) ?? []}
                {...cellProps}
              />
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  )
}
