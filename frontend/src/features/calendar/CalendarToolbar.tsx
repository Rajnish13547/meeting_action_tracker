import styles from './calendar.module.css'

interface CalendarToolbarProps {
  monthTitle: string
  onPrevious: () => void
  onNext: () => void
  onNewMeeting: () => void
}

export function CalendarToolbar(props: CalendarToolbarProps) {
  return (
    <div className={styles.toolbar}>
      <div>
        <h1 className="page-title">Shared Calendar</h1>
        <p className="page-sub">Everyone sees the same calendar</p>
      </div>
      <div className={styles.monthNav}>
        <button
          type="button"
          className={styles.arrow}
          aria-label="Previous month"
          onClick={props.onPrevious}
        >
          ‹
        </button>
        <h2 className={styles.monthTitle} aria-live="polite">
          {props.monthTitle}
        </h2>
        <button
          type="button"
          className={styles.arrow}
          aria-label="Next month"
          onClick={props.onNext}
        >
          ›
        </button>
        <button type="button" className="btn btn-primary" onClick={props.onNewMeeting}>
          + New Meeting
        </button>
      </div>
    </div>
  )
}
