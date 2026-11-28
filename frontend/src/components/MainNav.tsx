import { NavLink } from 'react-router'

import { DESTINATIONS } from './navigation'

export function MainNav({ className }: { className: string | undefined }) {
  return (
    <nav className={className} aria-label="Main">
      {DESTINATIONS.map((destination) => (
        <NavLink key={destination.to} to={destination.to}>
          {destination.label}
        </NavLink>
      ))}
    </nav>
  )
}
