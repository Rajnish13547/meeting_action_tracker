import { useParams } from 'react-router'

import { ApiError } from '../../api/errors'
import { NotFoundPage } from '../../app/NotFoundPage'
import { ErrorState } from '../../components/ErrorState'
import { LoadingState } from '../../components/LoadingState'
import { TaskList } from '../tasks/TaskList'
import { MeetingHeader } from './MeetingHeader'
import { useMeeting } from './useMeeting'

function parseMeetingId(raw: string | undefined): number | null {
  if (!raw || !/^[1-9]\d*$/.test(raw)) return null
  const id = Number(raw)
  return Number.isSafeInteger(id) ? id : null
}

const notFound = <NotFoundPage title="Meeting not found" />

function MeetingDetails({ meetingId }: { meetingId: number }) {
  const meeting = useMeeting(meetingId)

  if (meeting.error instanceof ApiError && meeting.error.status === 404) return notFound

  return (
    <>
      {meeting.isPending && <LoadingState label="Loading meeting…" />}
      {meeting.isError && (
        <ErrorState
          message="This meeting could not be loaded."
          onRetry={() => void meeting.refetch()}
        />
      )}
      {meeting.data && (
        <>
          <MeetingHeader meeting={meeting.data} />
          <TaskList meeting={meeting.data} />
        </>
      )}
    </>
  )
}

export function MeetingDetailsPage() {
  const meetingId = parseMeetingId(useParams().meetingId)
  if (meetingId === null) return notFound
  return <MeetingDetails key={meetingId} meetingId={meetingId} />
}
