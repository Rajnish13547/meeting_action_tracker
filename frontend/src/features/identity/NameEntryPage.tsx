import { useId, useState, type FormEvent } from 'react'
import { useLocation, useNavigate } from 'react-router'

import { ApiError, isClientError } from '../../api/errors'
import { NAME_MAX_LENGTH } from '../../lib/limits'
import styles from './identity.module.css'
import { usePerson } from './personContext'
import { useEnterName } from './useEnterName'

function returnAddress(state: unknown): string {
  const from = (state as { from?: unknown } | null)?.from
  return typeof from === 'string' && from.startsWith('/') ? from : '/calendar'
}

function failureMessage(error: unknown): string {
  if (error instanceof ApiError && isClientError(error)) {
    return error.fieldMessage('name') ?? error.message
  }
  return 'Could not continue. Check the connection and try again.'
}

export function NameEntryPage() {
  const [name, setName] = useState('')
  const [missing, setMissing] = useState(false)
  const { signIn } = usePerson()
  const navigate = useNavigate()
  const location = useLocation()
  const enterName = useEnterName()
  const inputId = useId()
  const errorId = useId()

  const error = missing
    ? 'Enter your name to continue.'
    : enterName.error
      ? failureMessage(enterName.error)
      : null

  function submit(event: FormEvent) {
    event.preventDefault()
    if (enterName.isPending) return
    if (!name.trim()) {
      setMissing(true)
      return
    }
    enterName.mutate(name, {
      onSuccess: (person) => {
        // The server returns the first saved spelling of this name.
        signIn(person.name)
        navigate(returnAddress(location.state), { replace: true })
      },
    })
  }

  return (
    <main className={styles.page}>
      <div className={`card ${styles.panel}`}>
        <div className={styles.mark} aria-hidden="true">
          M
        </div>
        <h1 className="page-title">Welcome to Meeting Action Tracker</h1>
        <p className="page-sub">Enter your name to see your meetings and tasks</p>
        <form className={styles.form} onSubmit={submit} noValidate>
          <div className="field">
            <label htmlFor={inputId}>Your name</label>
            <input
              id={inputId}
              className="input"
              value={name}
              maxLength={NAME_MAX_LENGTH}
              autoComplete="name"
              autoFocus
              placeholder="e.g. Sheba"
              aria-invalid={error ? true : undefined}
              aria-describedby={error ? errorId : undefined}
              onChange={(event) => {
                setName(event.target.value)
                setMissing(false)
                enterName.reset()
              }}
            />
            {error && (
              <p id={errorId} className="field-error" role="alert">
                {error}
              </p>
            )}
          </div>
          <button type="submit" className={styles.continue} disabled={enterName.isPending}>
            Continue
          </button>
        </form>
        <p className={styles.note}>
          No password needed — Meeting Action Tracker uses your name to find your meetings and
          tasks.
        </p>
      </div>
    </main>
  )
}
