import { screen, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import { aMeeting, aTask, john, sheba } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'

const meetingReturns = (meeting = aMeeting()) =>
  http.get('*/api/meetings/1', () => HttpResponse.json(meeting))

const open = (route = '/meetings/1') => renderApp({ route, name: 'John' })

describe('meeting details', () => {
  it('shows the title, date, creator, attendees, task count, and tasks', async () => {
    server.use(
      meetingReturns(
        aMeeting({
          tasks: [
            aTask(),
            aTask({ id: 12, title: 'Design document', assignee: sheba, status: 'IN_PROGRESS' }),
          ],
        }),
      ),
    )
    open()

    expect(await screen.findByRole('heading', { name: 'Project Discussion' })).toBeInTheDocument()
    expect(screen.getByText('10 September 2026')).toBeInTheDocument()
    expect(screen.getByText('Created by Sheba')).toBeInTheDocument()
    expect(screen.getByText('2 tasks')).toBeInTheDocument()
    const attendees = within(screen.getByRole('list', { name: 'Attendees' }))
    expect(attendees.getAllByRole('listitem')).toHaveLength(3)
    expect(attendees.getByText(john.name)).toBeInTheDocument()
    const rows = within(screen.getByRole('list', { name: 'Tasks' })).getAllByRole('listitem')
    expect(rows).toHaveLength(2)
    expect(rows[0]).toHaveTextContent('Prepare presentation')
    expect(rows[0]).toHaveTextContent('Assigned to Rahul')
    expect(rows[0]).toHaveTextContent('To Do')
    expect(rows[1]).toHaveTextContent('In Progress')
  })

  it('says when there are no tasks', async () => {
    server.use(meetingReturns())
    open()

    expect(await screen.findByText('No tasks yet.')).toBeInTheDocument()
    expect(screen.getByText('0 tasks')).toBeInTheDocument()
  })

  it('links back to the month of the meeting', async () => {
    server.use(meetingReturns())
    open()

    expect(await screen.findByRole('link', { name: /Back to calendar/ })).toHaveAttribute(
      'href',
      '/calendar?month=2026-09',
    )
  })

  it('shows loading, then an error with Retry that recovers', async () => {
    let attempts = 0
    server.use(
      http.get('*/api/meetings/1', () => {
        attempts += 1
        return attempts === 1 ? HttpResponse.error() : HttpResponse.json(aMeeting())
      }),
    )
    const { user } = open()
    expect(screen.getByRole('status')).toHaveTextContent('Loading meeting…')

    expect(await screen.findByRole('alert')).toHaveTextContent('could not be loaded')
    await user.click(screen.getByRole('button', { name: 'Retry' }))

    expect(await screen.findByRole('heading', { name: 'Project Discussion' })).toBeInTheDocument()
  })

  it('says when the meeting does not exist', async () => {
    server.use(
      http.get('*/api/meetings/99', () =>
        HttpResponse.json(
          { error: { code: 'MEETING_NOT_FOUND', message: 'Missing.', details: [] } },
          { status: 404 },
        ),
      ),
    )
    open('/meetings/99')

    expect(await screen.findByRole('heading', { name: 'Meeting not found' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Go to the calendar' })).toBeInTheDocument()
  })

  it.each(['abc', '0', '-1', '1.5', '99999999999999999999'])(
    'treats the address "%s" as not found without asking the server',
    (id) => {
      // An unexpected request would fail the test through the mock server.
      open(`/meetings/${id}`)

      expect(screen.getByRole('heading', { name: 'Meeting not found' })).toBeInTheDocument()
    },
  )
})
