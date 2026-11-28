import { useState } from 'react'
import { useSearchParams } from 'react-router'

import type { MeetingSummary } from '../../api/types'
import { ErrorState } from '../../components/ErrorState'
import { LoadingState } from '../../components/LoadingState'
import {
  addMonths,
  currentMonth,
  formatMonthParam,
  formatMonthTitle,
  monthGrid,
  parseMonthParam,
  todayIso,
} from '../../lib/date'
import { NARROW_QUERY, useMediaQuery } from '../../lib/useMediaQuery'
import { CreateMeetingDialog } from '../meetings/CreateMeetingDialog'
import styles from './calendar.module.css'
import { CalendarToolbar } from './CalendarToolbar'
import { DayDialog } from './DayDialog'
import { MonthGrid } from './MonthGrid'
import { useCalendarMeetings } from './useCalendarMeetings'

function groupByDate(meetings: MeetingSummary[]): Map<string, MeetingSummary[]> {
  const byDate = new Map<string, MeetingSummary[]>()
  for (const meeting of meetings) {
    byDate.set(meeting.date, [...(byDate.get(meeting.date) ?? []), meeting])
  }
  return byDate
}

export function CalendarPage() {
  const [params, setParams] = useSearchParams()
  const month = parseMonthParam(params.get('month'), currentMonth())
  const title = formatMonthTitle(month)
  const narrow = useMediaQuery(NARROW_QUERY)
  const meetings = useCalendarMeetings(month)
  const meetingsByDate = groupByDate(meetings.data?.items ?? [])

  /** null: closed. An empty string: open without a date. */
  const [createDate, setCreateDate] = useState<string | null>(null)
  const [openDay, setOpenDay] = useState<string | null>(null)

  const showMonth = (offset: number) =>
    setParams({ month: formatMonthParam(addMonths(month, offset)) })

  return (
    <>
      <CalendarToolbar
        monthTitle={title}
        onPrevious={() => showMonth(-1)}
        onNext={() => showMonth(1)}
        onNewMeeting={() => setCreateDate('')}
      />
      <div className={styles.status}>
        {meetings.isPending && <LoadingState label="Loading meetings…" />}
        {meetings.isError && (
          <ErrorState
            message="The meetings could not be loaded."
            onRetry={() => void meetings.refetch()}
          />
        )}
      </div>
      <MonthGrid
        title={title}
        weeks={monthGrid(month)}
        today={todayIso()}
        meetingsByDate={meetingsByDate}
        narrow={narrow}
        onCreate={setCreateDate}
        onShowDay={setOpenDay}
      />
      {openDay !== null && (
        <DayDialog
          date={openDay}
          meetings={meetingsByDate.get(openDay) ?? []}
          onClose={() => setOpenDay(null)}
          onCreate={() => {
            setCreateDate(openDay)
            setOpenDay(null)
          }}
        />
      )}
      {createDate !== null && (
        <CreateMeetingDialog initialDate={createDate} onClose={() => setCreateDate(null)} />
      )}
    </>
  )
}
