import { EmptyState } from '../../components/EmptyState'
import { ErrorState } from '../../components/ErrorState'
import { LoadingState } from '../../components/LoadingState'
import { MeetingListItem } from './MeetingListItem'
import styles from './meetings.module.css'
import { usePreviousMeetings } from './usePreviousMeetings'

export function PreviousMeetingsPage() {
  const meetings = usePreviousMeetings()

  return (
    <>
      <div className={styles.listHeader}>
        <h1 className="page-title">Previous Meetings</h1>
        <p className="page-sub">Past meetings you attended or created</p>
      </div>
      {meetings.isPending && <LoadingState label="Loading previous meetings…" />}
      {meetings.isError && (
        <ErrorState
          message="Previous meetings could not be loaded."
          onRetry={() => void meetings.refetch()}
        />
      )}
      {meetings.data &&
        (meetings.data.items.length === 0 ? (
          <div className="card">
            <EmptyState message="No past meetings yet." />
          </div>
        ) : (
          <ul className={`card ${styles.list}`} aria-label="Previous meetings">
            {meetings.data.items.map((meeting) => (
              <MeetingListItem key={meeting.id} meeting={meeting} />
            ))}
          </ul>
        ))}
    </>
  )
}
