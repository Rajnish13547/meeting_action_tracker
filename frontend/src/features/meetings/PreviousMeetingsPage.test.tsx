import { screen, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { aMeeting, aSummary } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'

const items = [
  aSummary({ id: 1, title: 'Project Discussion', date: '2026-09-10', taskCount: 3 }),
  aSummary({ id: 2, title: 'Sprint Planning', date: '2026-09-07', taskCount: 1 }),
  aSummary({ id: 3, title: 'Design Review', date: '2026-08-28', taskCount: 0 }),
]

const returns = (list = items) =>
  http.get('*/api/previous-meetings', () => HttpResponse.json({ items: list }))

const open = () => renderApp({ route: '/previous-meetings', name: 'Sheba' })
const entries = () =>
  within(screen.getByRole('list', { name: 'Previous meetings' })).getAllByRole('listitem')

describe('previous meetings', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date(2026, 8, 15, 0, 30))
  })
  afterEach(() => {
    vi.useRealTimers()
  })

  it('asks for meetings before the device’s local date today', async () => {
    let before: string | null = null
    server.use(
      http.get('*/api/previous-meetings', ({ request }) => {
        before = new URL(request.url).searchParams.get('before')
        return HttpResponse.json({ items: [] })
      }),
    )
    open()

    await screen.findByText('No past meetings yet.')

    expect(before).toBe('2026-09-15')
  })

  it('lists title, date, and task count in the order returned', async () => {
    server.use(returns())
    open()
    await screen.findByText('Project Discussion')

    expect(entries()).toHaveLength(3)
    expect(entries()[0]).toHaveTextContent('Project Discussion')
    expect(entries()[0]).toHaveTextContent('10 September 2026')
    expect(entries()[0]).toHaveTextContent('3 tasks')
    expect(entries()[1]).toHaveTextContent('1 task')
    expect(entries()[2]).toHaveTextContent('0 tasks')
  })

  it('opens a meeting', async () => {
    server.use(
      returns(),
      http.get('*/api/meetings/1', () => HttpResponse.json(aMeeting())),
    )
    const { user } = open()

    await user.click(await screen.findByRole('link', { name: /Project Discussion/ }))

    expect(screen.getByTestId('location')).toHaveTextContent('/meetings/1')
  })

  it('shows a clear empty message', async () => {
    server.use(returns([]))
    open()

    expect(await screen.findByText('No past meetings yet.')).toBeInTheDocument()
  })

  it('shows loading, then an error with Retry that recovers', async () => {
    let attempts = 0
    server.use(
      http.get('*/api/previous-meetings', () => {
        attempts += 1
        return attempts === 1 ? HttpResponse.error() : HttpResponse.json({ items })
      }),
    )
    const { user } = open()
    expect(screen.getByRole('status')).toHaveTextContent('Loading previous meetings…')

    expect(await screen.findByRole('alert')).toHaveTextContent('could not be loaded')
    await user.click(screen.getByRole('button', { name: 'Retry' }))

    expect(await screen.findByText('Sprint Planning')).toBeInTheDocument()
  })
})
