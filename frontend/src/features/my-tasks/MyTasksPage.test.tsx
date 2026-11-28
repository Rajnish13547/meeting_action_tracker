import { screen, waitFor, within } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import type { MyTask, TaskStatus } from '../../api/types'
import { aMeeting, aMyTask } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'

/** Holds a mock response back until the test releases it, so that timing never matters. */
function gate() {
  let release: () => void = () => {}
  const opened = new Promise<void>((resolve) => {
    release = resolve
  })
  return { opened, release: () => release() }
}

function serveTasks(initial: MyTask[] = [aMyTask()]) {
  const current = { items: initial }
  server.use(http.get('*/api/my-tasks', () => HttpResponse.json({ items: current.items })))
  return current
}

const open = () => renderApp({ route: '/my-tasks', name: 'Rahul' })
const column = (name: string) => screen.getByRole('region', { name })
const statusOf = (title: string) => screen.getByRole('combobox', { name: `Status of ${title}` })
const location = () => screen.getByTestId('location').textContent

const apiError = (status: number, code: string, message: string) =>
  HttpResponse.json({ error: { code, message, details: [] } }, { status })

describe('My Tasks', () => {
  it('shows three columns, each with an empty message', async () => {
    serveTasks([])
    open()

    for (const name of ['To Do', 'In Progress', 'Completed']) {
      await waitFor(() => expect(column(name)).toHaveTextContent('No tasks'))
    }
    expect(screen.getByText('Tasks assigned to Rahul, across all meetings')).toBeInTheDocument()
  })

  it('places the tasks the server returns under their status, with their meeting', async () => {
    serveTasks([
      aMyTask({ id: 11, title: 'Prepare presentation', status: 'TODO' }),
      aMyTask({ id: 12, title: 'Update timeline', status: 'IN_PROGRESS', meetingTitle: 'Review' }),
      aMyTask({ id: 13, title: 'Share notes', status: 'COMPLETED' }),
    ])
    open()

    await screen.findByText('Prepare presentation')

    expect(column('To Do')).toHaveTextContent('Prepare presentation')
    expect(column('In Progress')).toHaveTextContent('Update timeline')
    expect(column('In Progress')).toHaveTextContent('Review')
    expect(column('Completed')).toHaveTextContent('Share notes')
    expect(screen.getAllByRole('combobox')).toHaveLength(3)
    expect(screen.getByRole('button', { name: 'Drag Prepare presentation' })).toBeInTheDocument()
  })

  it('shows loading, then an error with Retry that recovers', async () => {
    let attempts = 0
    server.use(
      http.get('*/api/my-tasks', () => {
        attempts += 1
        return attempts === 1 ? HttpResponse.error() : HttpResponse.json({ items: [aMyTask()] })
      }),
    )
    const { user } = open()
    expect(screen.getByRole('status')).toHaveTextContent('Loading your tasks…')

    expect(await screen.findByRole('alert')).toHaveTextContent('could not be loaded')
    await user.click(screen.getByRole('button', { name: 'Retry' }))

    expect(await screen.findByText('Prepare presentation')).toBeInTheDocument()
  })

  it('moves a task at once, disables it while saving, and confirms', async () => {
    const current = serveTasks()
    const response = gate()
    let sent: unknown
    server.use(
      http.put('*/api/tasks/11/status', async ({ request }) => {
        sent = await request.json()
        await response.opened
        current.items = [aMyTask({ status: 'COMPLETED' })]
        return HttpResponse.json(aMyTask({ status: 'COMPLETED' }))
      }),
    )
    const { user } = open()
    await screen.findByText('Prepare presentation')

    await user.selectOptions(statusOf('Prepare presentation'), 'Completed')

    // Shown in its new column while the server has not answered yet.
    await waitFor(() => expect(column('Completed')).toHaveTextContent('Prepare presentation'))
    expect(statusOf('Prepare presentation')).toBeDisabled()
    response.release()

    expect(await screen.findByText('Status updated.')).toBeInTheDocument()
    // The control is released once the saved data has been reloaded.
    await waitFor(() => expect(statusOf('Prepare presentation')).toBeEnabled())
    expect(sent).toEqual({ status: 'COMPLETED' satisfies TaskStatus })
  })

  it('puts the task back and says the change was not saved', async () => {
    serveTasks()
    const response = gate()
    server.use(
      http.put('*/api/tasks/11/status', async () => {
        await response.opened
        return HttpResponse.error()
      }),
    )
    const { user } = open()
    await screen.findByText('Prepare presentation')

    await user.selectOptions(statusOf('Prepare presentation'), 'In Progress')
    await waitFor(() => expect(column('In Progress')).toHaveTextContent('Prepare presentation'))
    response.release()

    expect(await screen.findByText(/was not saved/)).toBeInTheDocument()
    await waitFor(() => expect(column('To Do')).toHaveTextContent('Prepare presentation'))
    expect(column('In Progress')).toHaveTextContent('No tasks')
  })

  it.each([
    [403, 'NOT_TASK_ASSIGNEE', 'Only the assigned person can do this.', /Only the assigned/],
    [404, 'TASK_NOT_FOUND', 'Missing.', 'This task no longer exists.'],
  ])('explains a %s answer and reloads the list', async (status, code, message, shown) => {
    const current = serveTasks()
    server.use(
      http.put('*/api/tasks/11/status', () => {
        current.items = []
        return apiError(status, code, message)
      }),
    )
    const { user } = open()
    await screen.findByText('Prepare presentation')

    await user.selectOptions(statusOf('Prepare presentation'), 'Completed')

    expect(await screen.findByText(shown)).toBeInTheDocument()
    await waitFor(() => expect(screen.queryByText('Prepare presentation')).not.toBeInTheDocument())
  })

  it.each([
    ['title', 'Prepare presentation'],
    ['meeting name', /Project Discussion/],
  ])('opens the meeting when the task %s is selected', async (_part, text) => {
    serveTasks()
    server.use(http.get('*/api/meetings/1', () => HttpResponse.json(aMeeting())))
    const { user } = open()

    await user.click(await screen.findByText(text))

    expect(location()).toBe('/meetings/1')
  })

  it('does not open the meeting when the status control is used', async () => {
    serveTasks()
    server.use(http.put('*/api/tasks/11/status', () => HttpResponse.json(aMyTask())))
    const { user } = open()
    await screen.findByText('Prepare presentation')

    await user.click(statusOf('Prepare presentation'))

    expect(location()).toBe('/my-tasks')
  })

  it('shows only the heading data the server sent, nothing for other people', async () => {
    serveTasks([aMyTask()])
    open()

    await screen.findByText('Prepare presentation')
    expect(within(column('To Do')).getAllByRole('listitem')).toHaveLength(1)
  })
})
