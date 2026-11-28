import type { MeetingDetail, MeetingSummary, MyTask, Person, Task } from '../api/types'

export const sheba: Person = { id: 1, name: 'Sheba' }
export const rahul: Person = { id: 2, name: 'Rahul' }
export const john: Person = { id: 3, name: 'John' }

export function aTask(overrides: Partial<Task> = {}): Task {
  return {
    id: 11,
    meetingId: 1,
    title: 'Prepare presentation',
    assignee: rahul,
    status: 'TODO',
    canChangeStatus: false,
    ...overrides,
  }
}

export function aMyTask(overrides: Partial<MyTask> = {}): MyTask {
  return {
    ...aTask({ canChangeStatus: true }),
    meetingTitle: 'Project Discussion',
    meetingDate: '2026-09-10',
    ...overrides,
  }
}

export function aMeeting(overrides: Partial<MeetingDetail> = {}): MeetingDetail {
  const tasks = overrides.tasks ?? []
  return {
    id: 1,
    title: 'Project Discussion',
    date: '2026-09-10',
    createdBy: sheba,
    attendees: [sheba, rahul, john],
    taskCount: tasks.length,
    canManageTasks: false,
    ...overrides,
    tasks,
  }
}

export function aSummary(overrides: Partial<MeetingSummary> = {}): MeetingSummary {
  return {
    id: 1,
    title: 'Project Discussion',
    date: '2026-09-10',
    createdBy: sheba,
    taskCount: 0,
    ...overrides,
  }
}
