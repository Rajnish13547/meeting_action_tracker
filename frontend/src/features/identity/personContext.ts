import { createContext, useContext } from 'react'

export interface PersonSession {
  name: string | null
  signIn: (name: string) => void
  signOut: () => void
}

export const PersonContext = createContext<PersonSession | null>(null)

export function usePerson(): PersonSession {
  const session = useContext(PersonContext)
  if (!session) throw new Error('usePerson requires PersonProvider')
  return session
}

/** The current name on screens that require one (inside RequirePerson). */
export function useCurrentName(): string {
  return usePerson().name ?? ''
}
