// Friendly names for the generated API types.
import type { components } from './schema'

type Schemas = components['schemas']

export type Person = Schemas['Person']
export type PersonCreate = Schemas['PersonCreate']
export type MeetingCreate = Schemas['MeetingCreate']
export type MeetingSummary = Schemas['MeetingSummary']
export type MeetingList = Schemas['MeetingList']
export type MeetingDetail = Schemas['MeetingDetail']
export type Task = Schemas['Task']
export type TaskStatus = Task['status']
export type TaskCreate = Schemas['TaskCreate']
export type TaskUpdate = Schemas['TaskUpdate']
export type TaskStatusUpdate = Schemas['TaskStatusUpdate']
export type MyTask = Schemas['MyTask']
export type MyTaskList = Schemas['MyTaskList']
