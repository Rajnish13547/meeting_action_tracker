import { screen, waitFor, within } from '@testing-library/react'
import { delay, http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'

import type { MeetingDetail } from '../../api/types'
import { aMeeting, aTask, rahul, sheba } from '../../test/factories'
import { renderApp } from '../../test/renderApp'
import { server } from '../../test/server'

const task = aTask()

/** Serves the meeting as `current.value`, which a write handler can change. */
function serveMeeting(initial: Partial<MeetingDetail> = {}) {
  const current = { value: aMeeting({ canManageTasks: true, tasks: [task], ...initial }) }
  server.use(http.get('*/api/meetings/1', () => HttpResponse.json(current.value)))
  return current
}

const apiError = (status: number, code: string, message: string, field?: string) =>
  HttpResponse.json(
    { error: { code, message, details: field ? [{ field, message }] : [] } },
    { status },
  )

async function openMeeting() {
  const view = renderApp({ route: '/meetings/1', name: 'Sheba' })
  await screen.findByRole('heading', { name: 'Project Discussion' })
  return view
}

const tasks = () => within(screen.getByRole('list', { name: 'Tasks' }))
const titleField = () => screen.getByLabelText('Task title')
const assigneeField = () => screen.getByLabelText('Assign to')

describe('task management', () => {
  it('offers add, edit, and delete to the creator only', async () => {
    serveMeeting({ canManageTasks: false })
    await openMeeting()

    expect(screen.queryByRole('button', { name: /Add Task/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Edit/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Delete/ })).not.toBeInTheDocument()
  })

  it('offers only the attendees as assignee, with none chosen', async () => {
    serveMeeting({ attendees: [sheba, rahul] })
    const { user } = await openMeeting()

    await user.click(screen.getByRole('button', { name: '+ Add Task' }))

    expect(titleField()).toHaveAttribute('maxlength', '200')
    expect(assigneeField()).toHaveValue('')
    expect(
      within(assigneeField())
        .getAllByRole('option')
        .map((option) => option.textContent),
    ).toEqual(['Choose a person', 'Sheba', 'Rahul'])
  })

  it('identifies a missing title and assignee without sending anything', async () => {
    serveMeeting()
    const { user } = await openMeeting()
    await user.click(screen.getByRole('button', { name: '+ Add Task' }))

    await user.click(screen.getByRole('button', { name: 'Add Task' }))

    expect(titleField()).toHaveAccessibleDescription('A title is required.')
    expect(assigneeField()).toHaveAccessibleDescription('Choose a person.')
  })

  it('adds one task and shows it', async () => {
    const meeting = serveMeeting({ tasks: [] })
    const sent: unknown[] = []
    server.use(
      http.post('*/api/meetings/1/tasks', async ({ request }) => {
        sent.push(await request.json())
        await delay(30)
        const created = aTask({ id: 20, title: 'Design document', assignee: rahul })
        meeting.value = aMeeting({ canManageTasks: true, tasks: [created] })
        return HttpResponse.json(created, { status: 201 })
      }),
    )
    const { user } = await openMeeting()
    await user.click(screen.getByRole('button', { name: '+ Add Task' }))
    await user.type(titleField(), 'Design document')
    await user.selectOptions(assigneeField(), 'Rahul')

    await user.dblClick(screen.getByRole('button', { name: 'Add Task' }))

    expect(await screen.findByText('Task added.')).toBeInTheDocument()
    expect(tasks().getByText('Design document')).toBeInTheDocument()
    expect(screen.getByText('1 task')).toBeInTheDocument()
    expect(screen.queryByLabelText('Task title')).not.toBeInTheDocument()
    expect(sent).toEqual([{ title: 'Design document', assigneeId: 2 }])
  })

  it('edits the title and assignee of a task', async () => {
    const meeting = serveMeeting()
    let sent: unknown
    server.use(
      http.patch('*/api/tasks/11', async ({ request }) => {
        sent = await request.json()
        const updated = aTask({ title: 'Final slides', assignee: sheba })
        meeting.value = aMeeting({ canManageTasks: true, tasks: [updated] })
        return HttpResponse.json(updated)
      }),
    )
    const { user } = await openMeeting()

    await user.click(screen.getByRole('button', { name: 'Edit Prepare presentation' }))
    expect(titleField()).toHaveValue('Prepare presentation')
    expect(assigneeField()).toHaveValue('2')
    await user.clear(titleField())
    await user.type(titleField(), 'Final slides')
    await user.selectOptions(assigneeField(), 'Sheba')
    await user.click(screen.getByRole('button', { name: 'Save' }))

    expect(await screen.findByText('Task updated.')).toBeInTheDocument()
    expect(tasks().getByText('Final slides')).toBeInTheDocument()
    expect(sent).toEqual({ title: 'Final slides', assigneeId: 1 })
  })

  it('deletes a task only after confirmation', async () => {
    const meeting = serveMeeting()
    let deletions = 0
    server.use(
      http.delete('*/api/tasks/11', () => {
        deletions += 1
        meeting.value = aMeeting({ canManageTasks: true, tasks: [] })
        return new HttpResponse(null, { status: 204 })
      }),
    )
    const { user } = await openMeeting()

    await user.click(screen.getByRole('button', { name: 'Delete Prepare presentation' }))
    const confirm = screen.getByRole('dialog', { name: 'Delete task?' })
    expect(confirm).toHaveTextContent('Prepare presentation')
    await user.click(within(confirm).getByRole('button', { name: 'Cancel' }))
    expect(deletions).toBe(0)

    await user.click(screen.getByRole('button', { name: 'Delete Prepare presentation' }))
    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Delete' }))

    expect(await screen.findByText('Task deleted.')).toBeInTheDocument()
    expect(screen.getByText('No tasks yet.')).toBeInTheDocument()
    expect(deletions).toBe(1)
  })

  it('shows a server field problem and keeps the input', async () => {
    serveMeeting()
    server.use(
      http.post('*/api/meetings/1/tasks', () =>
        apiError(
          422,
          'ASSIGNEE_NOT_ATTENDEE',
          "Choose one of this meeting's attendees.",
          'assigneeId',
        ),
      ),
    )
    const { user } = await openMeeting()
    await user.click(screen.getByRole('button', { name: '+ Add Task' }))
    await user.type(titleField(), 'Slides')
    await user.selectOptions(assigneeField(), 'Rahul')

    await user.click(screen.getByRole('button', { name: 'Add Task' }))

    expect(await screen.findByText("Choose one of this meeting's attendees.")).toBeInTheDocument()
    expect(titleField()).toHaveValue('Slides')
    expect(assigneeField()).toHaveValue('2')
  })

  it('says a failed save was not saved and keeps the input', async () => {
    serveMeeting()
    server.use(http.post('*/api/meetings/1/tasks', () => HttpResponse.error()))
    const { user } = await openMeeting()
    await user.click(screen.getByRole('button', { name: '+ Add Task' }))
    await user.type(titleField(), 'Slides')
    await user.selectOptions(assigneeField(), 'Rahul')

    await user.click(screen.getByRole('button', { name: 'Add Task' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('was not saved')
    expect(titleField()).toHaveValue('Slides')
    expect(screen.getByRole('button', { name: 'Add Task' })).toBeEnabled()
  })

  it('keeps the confirmation open when deleting fails', async () => {
    serveMeeting()
    server.use(http.delete('*/api/tasks/11', () => HttpResponse.error()))
    const { user } = await openMeeting()
    await user.click(screen.getByRole('button', { name: 'Delete Prepare presentation' }))

    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Delete' }))

    expect(await within(screen.getByRole('dialog')).findByRole('alert')).toHaveTextContent(
      'was not saved',
    )
  })

  it('reloads and explains when the person may no longer change tasks', async () => {
    const meeting = serveMeeting()
    server.use(
      http.delete('*/api/tasks/11', () => {
        meeting.value = aMeeting({ canManageTasks: false, tasks: [task] })
        return apiError(403, 'NOT_MEETING_CREATOR', 'Only the creator can change tasks.')
      }),
    )
    const { user } = await openMeeting()
    await user.click(screen.getByRole('button', { name: 'Delete Prepare presentation' }))

    await user.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Delete' }))

    expect(await screen.findByText('Only the creator can change tasks.')).toBeInTheDocument()
    await waitFor(() =>
      expect(screen.queryByRole('button', { name: /Add Task/ })).not.toBeInTheDocument(),
    )
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('reloads and explains when the task no longer exists', async () => {
    const meeting = serveMeeting()
    server.use(
      http.patch('*/api/tasks/11', () => {
        meeting.value = aMeeting({ canManageTasks: true, tasks: [] })
        return apiError(404, 'TASK_NOT_FOUND', 'Missing.')
      }),
    )
    const { user } = await openMeeting()
    await user.click(screen.getByRole('button', { name: 'Edit Prepare presentation' }))

    await user.click(screen.getByRole('button', { name: 'Save' }))

    expect(await screen.findByText('This task no longer exists.')).toBeInTheDocument()
    expect(await screen.findByText('No tasks yet.')).toBeInTheDocument()
    expect(screen.queryByLabelText('Task title')).not.toBeInTheDocument()
  })
})
