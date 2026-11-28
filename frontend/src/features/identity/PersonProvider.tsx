import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useSyncExternalStore, type ReactNode } from 'react'

import {
  clearPersonName,
  getPersonName,
  setPersonName,
  subscribePersonName,
} from '../../lib/personSession'
import { PersonContext, type PersonSession } from './personContext'

export function PersonProvider({ children }: { children: ReactNode }) {
  const name = useSyncExternalStore(subscribePersonName, getPersonName)
  const queryClient = useQueryClient()

  // Whenever there is no current person, nothing loaded for the previous one may remain.
  useEffect(() => {
    if (name === null) queryClient.removeQueries()
  }, [name, queryClient])

  const session = useMemo<PersonSession>(
    () => ({ name, signIn: setPersonName, signOut: clearPersonName }),
    [name],
  )

  return <PersonContext.Provider value={session}>{children}</PersonContext.Provider>
}
