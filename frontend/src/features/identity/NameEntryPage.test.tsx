import { screen, waitFor, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import { aSummary } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'
import { setNarrow } from '../../test/viewport'

const emptyCalendar = http.get('*/api/meetings', () => HttpResponse.json({ items: [] }))

function enterNameReturns(name: string) {
  return http.post('*/api/people', () => HttpResponse.json({ id: 2, name }, { status: 200 }))
}

const location = () => screen.getByTestId('location').textContent

describe('name entry', () => {
  it('shows the product name, a name field, and Continue, with no password or role', () => {
    renderApp({ route: '/enter' })

    expect(screen.getByRole('heading', { name: /Meeting Action Tracker/ })).toBeInTheDocument()
    expect(screen.getByLabelText('Your name')).toHaveAttribute('maxlength', '50')
    expect(screen.getByRole('button', { name: 'Continue' })).toBeInTheDocument()
    expect(document.querySelector('input[type="password"]')).toBeNull()
    expect(screen.queryByRole('combobox')).not.toBeInTheDocument()
  })

  it('requires a name and stays on the page', async () => {
    const { user } = renderApp({ route: '/enter' })

    await user.type(screen.getByLabelText('Your name'), '   ')
    await user.click(screen.getByRole('button', { name: 'Continue' }))

    expect(screen.getByText('Enter your name to continue.')).toBeInTheDocument()
    expect(location()).toBe('/enter')
  })

  it('uses the saved spelling the server returns and opens the calendar', async () => {
    server.use(enterNameReturns('Rahul'), emptyCalendar)
    const { user } = renderApp({ route: '/enter' })

    await user.type(screen.getByLabelText('Your name'), 'rahul{Enter}')

    await screen.findByRole('heading', { name: 'Shared Calendar' })
    expect(within(screen.getByRole('banner')).getByText('Rahul')).toBeInTheDocument()
    expect(window.sessionStorage.getItem('mat.personName')).toBe('Rahul')
    expect(window.sessionStorage).toHaveLength(1)
  })

  it('sends people without a name to name entry and brings them back', async () => {
    server.use(enterNameReturns('Rahul'), emptyCalendar)
    const { user } = renderApp({ route: '/calendar?month=2026-09' })
    expect(location()).toBe('/enter')

    await user.type(screen.getByLabelText('Your name'), 'Rahul{Enter}')

    await waitFor(() => expect(location()).toBe('/calendar?month=2026-09'))
  })

  it('keeps the name across a reload', async () => {
    server.use(emptyCalendar)
    renderApp({ route: '/calendar', name: 'Sheba' })

    expect(await screen.findByRole('heading', { name: 'Shared Calendar' })).toBeInTheDocument()
  })

  it('switching names clears everything about the previous person', async () => {
    server.use(http.get('*/api/meetings', () => HttpResponse.json({ items: [aSummary()] })))
    const { user, queryClient } = renderApp({ route: '/calendar?month=2026-09', name: 'Sheba' })
    await screen.findByRole('link', { name: 'Project Discussion' })

    await user.click(screen.getByRole('button', { name: 'Not you? Switch' }))

    expect(await screen.findByLabelText('Your name')).toHaveValue('')
    expect(window.sessionStorage.getItem('mat.personName')).toBeNull()
    expect(queryClient.getQueryCache().getAll()).toHaveLength(0)
    expect(screen.queryByText('Sheba')).not.toBeInTheDocument()
  })

  it('returns to name entry when the server says a name is required', async () => {
    server.use(
      http.get('*/api/meetings', () =>
        HttpResponse.json(
          { error: { code: 'NAME_REQUIRED', message: 'A name is required.', details: [] } },
          { status: 422 },
        ),
      ),
    )
    renderApp({ route: '/calendar', name: 'Sheba' })

    expect(await screen.findByLabelText('Your name')).toBeInTheDocument()
  })

  it.each([
    [
      'a rejected name',
      () =>
        HttpResponse.json(
          {
            error: {
              code: 'INVALID_NAME',
              message: 'The name contains characters that cannot be saved.',
              details: [
                { field: 'name', message: 'The name contains characters that cannot be saved.' },
              ],
            },
          },
          { status: 422 },
        ),
      'The name contains characters that cannot be saved.',
    ],
    ['an unreachable server', () => HttpResponse.error(), /Could not continue/],
  ])('explains %s and keeps the typed name', async (_case, respond, message) => {
    server.use(http.post('*/api/people', respond))
    const { user } = renderApp({ route: '/enter' })

    await user.type(screen.getByLabelText('Your name'), 'Rahul{Enter}')

    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(screen.getByLabelText('Your name')).toHaveValue('Rahul')
    expect(location()).toBe('/enter')
  })

  it.each([
    ['wide', false],
    ['narrow', true],
  ])('offers exactly the three destinations on a %s screen', async (_size, narrow) => {
    server.use(emptyCalendar)
    setNarrow(narrow)
    renderApp({ route: '/calendar', name: 'Sheba' })

    const nav = await screen.findByRole('navigation', { name: 'Main' })

    expect(
      within(nav)
        .getAllByRole('link')
        .map((link) => link.textContent),
    ).toEqual(['Calendar', 'My Tasks', 'Previous Meetings'])
    expect(within(nav).getByRole('link', { name: 'Calendar' })).toHaveAttribute(
      'aria-current',
      'page',
    )
    expect(screen.getByRole('banner').contains(nav)).toBe(!narrow)
  })

  it('shows a not-found page with a way back', () => {
    renderApp({ route: '/admin', name: 'Sheba' })

    expect(screen.getByRole('heading', { name: 'Page not found' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Go to the calendar' })).toHaveAttribute(
      'href',
      '/calendar',
    )
  })
})
