import { act, screen, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'

import { aMeeting } from '../test/factories'
import { renderApp } from '../test/renderApp'
import { server } from '../test/server'
import { setNarrow } from '../test/viewport'

const destinations = ['Calendar', 'My Tasks', 'Previous Meetings']
const navigation = () => screen.getByRole('navigation', { name: 'Main' })
const activeLinks = () =>
  within(navigation())
    .getAllByRole('link')
    .filter((link) => link.getAttribute('aria-current') === 'page')
    .map((link) => link.textContent)

describe('bottom navigation on narrow screens', () => {
  beforeEach(() => {
    setNarrow(true)
    server.use(
      http.get('*/api/meetings', () => HttpResponse.json({ items: [] })),
      http.get('*/api/meetings/1', () => HttpResponse.json(aMeeting())),
      http.get('*/api/my-tasks', () => HttpResponse.json({ items: [] })),
      http.get('*/api/previous-meetings', () => HttpResponse.json({ items: [] })),
    )
  })

  it.each([
    ['/calendar', ['Calendar']],
    ['/my-tasks', ['My Tasks']],
    ['/previous-meetings', ['Previous Meetings']],
    ['/meetings/1', []],
    ['/unknown', []],
  ])('on %s offers the three destinations and marks the active one', (route, active) => {
    renderApp({ route, name: 'Sheba' })

    expect(screen.getAllByRole('navigation')).toHaveLength(1)
    expect(
      within(navigation())
        .getAllByRole('link')
        .map((link) => link.textContent),
    ).toEqual(destinations)
    expect(activeLinks()).toEqual(active)
    expect(screen.getByRole('banner').contains(navigation())).toBe(false)
  })

  it('moves between all three destinations', async () => {
    const { user } = renderApp({ route: '/calendar', name: 'Sheba' })

    for (const destination of ['My Tasks', 'Previous Meetings', 'Calendar']) {
      await user.click(within(navigation()).getByRole('link', { name: destination }))
      expect(activeLinks()).toEqual([destination])
    }
  })

  it('moves into the top bar when the screen becomes wide', () => {
    renderApp({ route: '/calendar', name: 'Sheba' })

    act(() => setNarrow(false))

    expect(screen.getByRole('banner').contains(navigation())).toBe(true)
  })
})
