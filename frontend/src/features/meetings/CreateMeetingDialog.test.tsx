import { screen, within } from '@testing-library/react'
import type { UserEvent } from '@testing-library/user-event'
import { delay, http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'

import type { MeetingCreate } from '../../api/types'
import { aMeeting } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'

const location = () => screen.getByTestId('location').textContent
const dialog = () => screen.getByRole('dialog', { name: 'Create Meeting' })
const attendees = () =>
  within(within(dialog()).getByRole('list', { name: 'Attendees' }))
    .getAllByRole('listitem')
    .map((item) => item.getAttribute('data-name'))

async function openForm(date = '10 September 2026') {
  const view = renderApp({ route: '/calendar?month=2026-09', name: 'Sheba' })
  await view.user.click(screen.getByRole('button', { name: `Create meeting on ${date}` }))
  return view
}

async function addAttendee(user: UserEvent, name: string) {
  await user.type(screen.getByLabelText('Add attendee'), name)
  await user.click(screen.getByRole('button', { name: 'Add' }))
}

const submit = (user: UserEvent) =>
  user.click(within(dialog()).getByRole('button', { name: 'Create Meeting' }))

describe('create meeting', () => {
  beforeEach(() => {
    server.use(http.get('*/api/meetings', () => HttpResponse.json({ items: [] })))
  })

  it('pre-fills the date and lists the creator', async () => {
    await openForm()

    expect(screen.getByLabelText('Date')).toHaveValue('2026-09-10')
    expect(attendees()).toEqual(['Sheba'])
  })

  it('limits title and name length', async () => {
    await openForm()

    expect(screen.getByLabelText('Meeting title')).toHaveAttribute('maxlength', '120')
    expect(screen.getByLabelText('Add attendee')).toHaveAttribute('maxlength', '50')
  })

  it('adds and removes attendees, ignoring blanks and exact repeats', async () => {
    const { user } = await openForm()

    await addAttendee(user, '  Rahul ')
    await user.type(screen.getByLabelText('Add attendee'), 'John{Enter}')
    await addAttendee(user, 'Rahul')
    await addAttendee(user, '   ')
    expect(attendees()).toEqual(['Sheba', 'Rahul', 'John'])

    await user.click(screen.getByRole('button', { name: 'Remove Sheba' }))
    expect(attendees()).toEqual(['Rahul', 'John'])
    expect(dialog()).toBeInTheDocument()
  })

  it('leaves it to the server to decide whether different capitals are one person', async () => {
    const { user } = await openForm()

    await addAttendee(user, 'rahul')
    await addAttendee(user, 'Rahul')

    expect(attendees()).toEqual(['Sheba', 'rahul', 'Rahul'])
  })

  it('identifies a missing title and date and keeps the other entries', async () => {
    const { user } = renderApp({ route: '/calendar?month=2026-09', name: 'Sheba' })
    await user.click(screen.getByRole('button', { name: '+ New Meeting' }))
    await addAttendee(user, 'Rahul')

    await submit(user)

    expect(screen.getByLabelText('Meeting title')).toHaveAccessibleDescription(
      'A title is required.',
    )
    expect(screen.getByLabelText('Date')).toHaveAccessibleDescription('A date is required.')
    expect(attendees()).toEqual(['Sheba', 'Rahul'])
  })

  it('creates exactly one meeting and opens it', async () => {
    const sent: MeetingCreate[] = []
    server.use(
      http.post('*/api/meetings', async ({ request }) => {
        sent.push((await request.json()) as MeetingCreate)
        await delay(30)
        return HttpResponse.json(aMeeting({ id: 10 }), { status: 201 })
      }),
      http.get('*/api/meetings/10', () => HttpResponse.json(aMeeting({ id: 10 }))),
    )
    const { user } = await openForm()
    await user.type(screen.getByLabelText('Meeting title'), 'Project Discussion')
    await addAttendee(user, 'Rahul')
    // A name still in the box is included, so nobody is silently left out.
    await user.type(screen.getByLabelText('Add attendee'), 'John')

    await user.dblClick(within(dialog()).getByRole('button', { name: 'Create Meeting' }))

    expect(await screen.findByRole('heading', { name: 'Project Discussion' })).toBeInTheDocument()
    expect(location()).toBe('/meetings/10')
    expect(screen.getByText('Meeting created.')).toBeInTheDocument()
    expect(sent).toEqual([
      {
        title: 'Project Discussion',
        date: '2026-09-10',
        attendees: ['Sheba', 'Rahul', 'John'],
      },
    ])
  })

  it.each([
    [
      'a field problem from the server',
      () =>
        HttpResponse.json(
          {
            error: {
              code: 'INVALID_NAME',
              message: 'A name must be at most 50 characters.',
              details: [{ field: 'attendees', message: 'A name must be at most 50 characters.' }],
            },
          },
          { status: 422 },
        ),
      'A name must be at most 50 characters.',
    ],
    ['a failed save', () => HttpResponse.error(), /was not saved/],
  ])('shows %s and keeps all input', async (_case, respond, message) => {
    server.use(http.post('*/api/meetings', respond))
    const { user } = await openForm()
    await user.type(screen.getByLabelText('Meeting title'), 'Plan')
    await addAttendee(user, 'Rahul')

    await submit(user)

    expect(await screen.findByText(message)).toBeInTheDocument()
    expect(screen.getByLabelText('Meeting title')).toHaveValue('Plan')
    expect(attendees()).toEqual(['Sheba', 'Rahul'])
    expect(within(dialog()).getByRole('button', { name: 'Create Meeting' })).toBeEnabled()
  })

  it('can be cancelled with the button or Escape', async () => {
    const { user } = await openForm()
    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: '+ New Meeting' }))
    await user.keyboard('{Escape}')
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })
})
