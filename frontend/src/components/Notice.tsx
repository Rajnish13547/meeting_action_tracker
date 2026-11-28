import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'

import styles from './components.module.css'
import { NoticeContext, type NoticeKind, type Notify } from './noticeContext'

const VISIBLE_MS = 5000

interface Notice {
  id: number
  message: string
  kind: NoticeKind
}

export function NoticeProvider({ children }: { children: ReactNode }) {
  const [notice, setNotice] = useState<Notice | null>(null)
  const nextId = useRef(0)
  const timer = useRef<number | undefined>(undefined)

  useEffect(() => () => window.clearTimeout(timer.current), [])

  const notify = useCallback<Notify>((message, kind = 'success') => {
    nextId.current += 1
    const id = nextId.current
    // Only the latest message is shown, so that messages never pile up over the screen.
    setNotice({ id, message, kind })
    window.clearTimeout(timer.current)
    timer.current = window.setTimeout(() => setNotice(null), VISIBLE_MS)
  }, [])

  return (
    <NoticeContext.Provider value={notify}>
      {children}
      <div className={styles.noticeRegion} aria-live="polite">
        {notice && (
          <div
            key={notice.id}
            className={notice.kind === 'error' ? styles.noticeError : styles.notice}
          >
            {notice.message}
          </div>
        )}
      </div>
    </NoticeContext.Provider>
  )
}
