import { Navigate, Outlet, useLocation } from 'react-router'

import { usePerson } from './personContext'

/** Screens behind this route need a name (BR-01). */
export function RequirePerson() {
  const { name } = usePerson()
  const location = useLocation()

  if (!name) {
    const from = `${location.pathname}${location.search}`
    return <Navigate to="/enter" replace state={{ from }} />
  }
  return <Outlet key={name} />
}
