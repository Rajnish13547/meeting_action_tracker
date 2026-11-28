import { createContext, useContext } from 'react'

export type NoticeKind = 'success' | 'error'
export type Notify = (message: string, kind?: NoticeKind) => void

export const NoticeContext = createContext<Notify | null>(null)

/** Shows a short announced message. */
export function useNotify(): Notify {
  const notify = useContext(NoticeContext)
  if (!notify) throw new Error('useNotify requires NoticeProvider')
  return notify
}
