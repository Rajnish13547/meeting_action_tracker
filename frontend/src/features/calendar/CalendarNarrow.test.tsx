import { screen, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'

import { aSummary } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'
import { setNarrow } from '../../test/viewport'

const crowded = Array.from({ length: 8 }, (_, index) =>
  aSummary({ id: index + 1, title: `Meeting ${index + 1}` }),
)

const open = () => renderApp({ route: '/calendar?month=2026-09', name: 'Sheba' })

describe('calendar on narrow screens', () => {
  beforeEach(() => {
    setNarrow(true)
    server.use(http.get('*/api/meetings', () => HttpResponse.json({ items: crowded })))
  })

  it('shows a count instead of titles', async () => {
    open()

    expect(
      await screen.findByRole('button', { name: '10 September 2026, 8 meetings' }),
    ).toHaveTextContent('108')
    expect(screen.queryByRole('link', { name: 'Meeting 1' })).not.toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: '11 September 2026, no meetings' }),
    ).toBeInTheDocument()
  })

  it('reaches every meeting on a crowded date and can create another', async () => {
    const { user } = open()

    await user.click(await screen.findByRole('button', { name: '10 September 2026, 8 meetings' }))

    const dayList = screen.getByRole('dialog', { name: '10 September 2026' })
    expect(
      within(dayList)
        .getAllByRole('link')
        .map((link) => link.textContent),
    ).toEqual(crowded.map((meeting) => meeting.title))
    await user.click(within(dayList).getByRole('button', { name: 'Create meeting' }))
    expect(screen.getByRole('dialog', { name: 'Create Meeting' })).toBeInTheDocument()
    expect(screen.getByLabelText('Date')).toHaveValue('2026-09-10')
  })

  it('offers creating on an empty date', async () => {
    const { user } = open()

    await user.click(screen.getByRole('button', { name: /^11 September 2026/ }))

    expect(screen.getByRole('dialog')).toHaveTextContent('No meetings on this date.')
    await user.click(screen.getByRole('button', { name: 'Create meeting' }))
    expect(screen.getByLabelText('Date')).toHaveValue('2026-09-11')
  })

  it('opens a meeting from the day list', async () => {
    server.use(http.get('*/api/meetings/3', () => HttpResponse.error()))
    const { user } = open()
    await user.click(await screen.findByRole('button', { name: '10 September 2026, 8 meetings' }))

    await user.click(screen.getByRole('link', { name: 'Meeting 3' }))

    expect(screen.getByTestId('location')).toHaveTextContent('/meetings/3')
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })
})
