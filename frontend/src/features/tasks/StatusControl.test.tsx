import { screen, waitFor, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import type { Task } from '../../api/types'
import { aMeeting, aTask, sheba } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'

const mine = aTask({ id: 11, canChangeStatus: true })
const theirs = aTask({ id: 12, title: 'Design document', assignee: sheba })

function serveMeeting(tasks: Task[] = [mine, theirs]) {
  const current = { tasks }
  server.use(
    http.get('*/api/meetings/1', () => HttpResponse.json(aMeeting({ tasks: current.tasks }))),
  )
  return current
}

async function openMeeting() {
  const view = renderApp({ route: '/meetings/1', name: 'Rahul' })
  await screen.findByRole('heading', { name: 'Project Discussion' })
  return view
}

const rows = () => within(screen.getByRole('list', { name: 'Tasks' })).getAllByRole('listitem')
const control = () => screen.getByRole('combobox', { name: 'Status of Prepare presentation' })

describe('status in meeting details', () => {
  it('offers a control only for the person’s own task', async () => {
    serveMeeting()
    await openMeeting()

    expect(control()).toHaveValue('TODO')
    expect(
      within(control())
        .getAllByRole('option')
        .map((option) => option.textContent),
    ).toEqual(['To Do', 'In Progress', 'Completed'])
    expect(screen.getAllByRole('combobox')).toHaveLength(1)
    expect(rows()[1]).toHaveTextContent('To Do')
  })

  it('saves the chosen status', async () => {
    const current = serveMeeting()
    server.use(
      http.put('*/api/tasks/11/status', () => {
        current.tasks = [{ ...mine, status: 'IN_PROGRESS' }, theirs]
        return HttpResponse.json({ ...mine, status: 'IN_PROGRESS' })
      }),
    )
    const { user } = await openMeeting()

    await user.selectOptions(control(), 'In Progress')

    expect(await screen.findByText('Status updated.')).toBeInTheDocument()
    expect(control()).toHaveValue('IN_PROGRESS')
  })

  it('reloads and removes the control when the task was reassigned', async () => {
    const current = serveMeeting()
    server.use(
      http.put('*/api/tasks/11/status', () => {
        current.tasks = [{ ...mine, assignee: sheba, canChangeStatus: false }, theirs]
        return HttpResponse.json(
          {
            error: {
              code: 'NOT_TASK_ASSIGNEE',
              message: "Only the assigned person can change this task's status.",
              details: [],
            },
          },
          { status: 403 },
        )
      }),
    )
    const { user } = await openMeeting()

    await user.selectOptions(control(), 'Completed')

    expect(await screen.findByText(/Only the assigned person/)).toBeInTheDocument()
    await waitFor(() => expect(screen.queryByRole('combobox')).not.toBeInTheDocument())
    expect(rows()[0]).toHaveTextContent('To Do')
  })

  it('says a deleted task no longer exists and reloads', async () => {
    const current = serveMeeting()
    server.use(
      http.put('*/api/tasks/11/status', () => {
        current.tasks = [theirs]
        return HttpResponse.json(
          { error: { code: 'TASK_NOT_FOUND', message: 'Missing.', details: [] } },
          { status: 404 },
        )
      }),
    )
    const { user } = await openMeeting()

    await user.selectOptions(control(), 'Completed')

    expect(await screen.findByText('This task no longer exists.')).toBeInTheDocument()
    await waitFor(() => expect(rows()).toHaveLength(1))
  })
})
