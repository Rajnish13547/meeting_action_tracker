import { Link } from 'react-router'

export function NotFoundPage({ title = 'Page not found' }: { title?: string }) {
  return (
    <div>
      <h1 className="page-title">{title}</h1>
      <p className="page-sub">
        <Link to="/calendar">Go to the calendar</Link>
      </p>
    </div>
  )
}
