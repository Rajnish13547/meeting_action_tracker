import { screen, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { aMeeting, aSummary } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'
import { setNarrow } from '../../test/viewport'

const location = () => screen.getByTestId('location').textContent

const crowded = [
  aSummary({ id: 1, title: 'Project Discussion' }),
  aSummary({ id: 2, title: 'Sprint Planning' }),
  aSummary({ id: 3, title: 'Design Review' }),
]

function meetingsReturn(items = [aSummary()], requests: string[] = []) {
  return http.get('*/api/meetings', ({ request }) => {
    const url = new URL(request.url)
    requests.push(`${url.searchParams.get('from')}..${url.searchParams.get('to')}`)
    const from = url.searchParams.get('from') ?? ''
    const to = url.searchParams.get('to') ?? ''
    return HttpResponse.json({ items: items.filter((m) => m.date >= from && m.date <= to) })
  })
}

describe('shared calendar', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date(2026, 8, 15, 12))
  })
  afterEach(() => {
    vi.useRealTimers()
  })

  it('opens on the current month with today highlighted and its meetings shown', async () => {
    const requests: string[] = []
    server.use(meetingsReturn([aSummary()], requests))
    renderApp({ route: '/calendar', name: 'Sheba' })

    expect(screen.getByRole('heading', { name: 'September 2026' })).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: 'Create meeting on 15 September 2026' }),
    ).toHaveAttribute('aria-current', 'date')
    expect(await screen.findByRole('link', { name: 'Project Discussion' })).toBeInTheDocument()
    expect(requests).toEqual(['2026-09-01..2026-09-30'])
    expect(screen.getAllByRole('button', { name: /^Create meeting on/ })).toHaveLength(30)
  })

  it('moves to the previous and next month', async () => {
    const requests: string[] = []
    server.use(meetingsReturn([aSummary()], requests))
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })
    await screen.findByRole('link', { name: 'Project Discussion' })

    await user.click(screen.getByRole('button', { name: 'Next month' }))
    expect(screen.getByRole('heading', { name: 'October 2026' })).toBeInTheDocument()
    expect(location()).toBe('/calendar?month=2026-10')
    expect(screen.queryByRole('link', { name: 'Project Discussion' })).not.toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Previous month' }))
    await user.click(screen.getByRole('button', { name: 'Previous month' }))
    expect(screen.getByRole('heading', { name: 'August 2026' })).toBeInTheDocument()
    expect(requests).toContain('2026-08-01..2026-08-31')
  })

  it('uses the current month for an invalid address', () => {
    server.use(meetingsReturn())
    renderApp({ route: '/calendar?month=2026-13', name: 'Sheba' })

    expect(screen.getByRole('heading', { name: 'September 2026' })).toBeInTheDocument()
  })

  it('opens the create form for a selected date', async () => {
    server.use(meetingsReturn())
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })

    await user.click(screen.getByRole('button', { name: 'Create meeting on 22 September 2026' }))

    const dialog = screen.getByRole('dialog', { name: 'Create Meeting' })
    expect(within(dialog).getByLabelText('Date')).toHaveValue('2026-09-22')
  })

  it('opens the create form without a date from "+ New Meeting"', async () => {
    server.use(meetingsReturn())
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })

    await user.click(screen.getByRole('button', { name: '+ New Meeting' }))

    expect(screen.getByLabelText('Date')).toHaveValue('')
  })

  it('reaches every meeting on a crowded date', async () => {
    server.use(meetingsReturn(crowded))
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })
    await screen.findByRole('link', { name: 'Sprint Planning' })
    expect(screen.queryByRole('link', { name: 'Design Review' })).not.toBeInTheDocument()

    await user.click(
      screen.getByRole('button', { name: 'Show all 3 meetings on 10 September 2026' }),
    )

    const dialog = screen.getByRole('dialog', { name: '10 September 2026' })
    expect(within(dialog).getAllByRole('link')).toHaveLength(3)
    expect(within(dialog).getByRole('button', { name: 'Create meeting' })).toBeInTheDocument()
  })

  it('opens a meeting', async () => {
    server.use(
      meetingsReturn(),
      http.get('*/api/meetings/1', () => HttpResponse.json(aMeeting())),
    )
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })

    await user.click(await screen.findByRole('link', { name: 'Project Discussion' }))

    expect(location()).toBe('/meetings/1')
  })

  it('shows loading, then an error with Retry that recovers', async () => {
    let attempts = 0
    server.use(
      http.get('*/api/meetings', () => {
        attempts += 1
        return attempts === 1 ? HttpResponse.error() : HttpResponse.json({ items: [aSummary()] })
      }),
    )
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })
    expect(screen.getByRole('status')).toHaveTextContent('Loading meetings…')

    expect(await screen.findByRole('alert')).toHaveTextContent('could not be loaded')
    await user.click(screen.getByRole('button', { name: 'Retry' }))

    expect(await screen.findByRole('link', { name: 'Project Discussion' })).toBeInTheDocument()
  })

  it('on a narrow screen, selecting a date lists its meetings and offers Create', async () => {
    setNarrow(true)
    server.use(meetingsReturn(crowded))
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })

    await user.click(await screen.findByRole('button', { name: '10 September 2026, 3 meetings' }))
    const dayList = screen.getByRole('dialog', { name: '10 September 2026' })
    expect(within(dayList).getAllByRole('link')).toHaveLength(3)

    await user.click(within(dayList).getByRole('button', { name: 'Create meeting' }))

    expect(screen.getByLabelText('Date')).toHaveValue('2026-09-10')
  })
})
