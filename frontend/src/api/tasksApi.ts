import { request } from './httpClient'
import type {
  MyTaskList,
  Task,
  TaskCreate,
  TaskStatus,
  TaskStatusUpdate,
  TaskUpdate,
} from './types'

export const tasksApi = {
  create(meetingId: number, task: TaskCreate): Promise<Task> {
    return request<Task>(`/meetings/${meetingId}/tasks`, { method: 'POST', body: task })
  },

  update(taskId: number, changes: TaskUpdate): Promise<Task> {
    return request<Task>(`/tasks/${taskId}`, { method: 'PATCH', body: changes })
  },

  remove(taskId: number): Promise<undefined> {
    return request<undefined>(`/tasks/${taskId}`, { method: 'DELETE' })
  },

  setStatus(taskId: number, status: TaskStatus): Promise<Task> {
    const body: TaskStatusUpdate = { status }
    return request<Task>(`/tasks/${taskId}/status`, { method: 'PUT', body })
  },

  listMine(signal?: AbortSignal): Promise<MyTaskList> {
    return request<MyTaskList>('/my-tasks', { signal })
  },
}
