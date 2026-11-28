import { useId } from 'react'

import { NAME_MAX_LENGTH } from '../../lib/limits'
import styles from './meetings.module.css'

interface AttendeeInputProps {
  names: string[]
  draft: string
  error: string | undefined
  onDraftChange: (draft: string) => void
  onAdd: () => void
  onRemove: (name: string) => void
}

export function AttendeeInput(props: AttendeeInputProps) {
  const inputId = useId()
  const errorId = useId()

  return (
    <div className="field">
      <label htmlFor={inputId}>Add attendee</label>
      <ul className={styles.chips} aria-label="Attendees">
        {props.names.map((name) => (
          <li key={name} className={styles.chip} data-name={name}>
            <span>{name}</span>
            <button
              type="button"
              className={styles.remove}
              aria-label={`Remove ${name}`}
              onClick={() => props.onRemove(name)}
            >
              ×
            </button>
          </li>
        ))}
      </ul>
      <div className={styles.addRow}>
        <input
          id={inputId}
          className="input"
          value={props.draft}
          maxLength={NAME_MAX_LENGTH}
          placeholder="Add a name"
          aria-invalid={props.error ? true : undefined}
          aria-describedby={props.error ? errorId : undefined}
          onChange={(event) => props.onDraftChange(event.target.value)}
          onKeyDown={(event) => {
            // Enter adds the name instead of submitting the whole form.
            if (event.key === 'Enter' && !event.nativeEvent.isComposing) {
              event.preventDefault()
              props.onAdd()
            }
          }}
        />
        <button type="button" className="btn btn-ghost" onClick={props.onAdd}>
          Add
        </button>
      </div>
      {props.error && (
        <p id={errorId} className="field-error">
          {props.error}
        </p>
      )}
    </div>
  )
}
