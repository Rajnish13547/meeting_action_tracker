import { request } from './httpClient'
import type { MeetingCreate, MeetingDetail, MeetingList } from './types'

export const meetingsApi = {
  list(from: string, to: string, signal?: AbortSignal): Promise<MeetingList> {
    return request<MeetingList>('/meetings', { query: { from, to }, signal })
  },

  get(meetingId: number, signal?: AbortSignal): Promise<MeetingDetail> {
    return request<MeetingDetail>(`/meetings/${meetingId}`, { signal })
  },

  listPrevious(before: string, signal?: AbortSignal): Promise<MeetingList> {
    return request<MeetingList>('/previous-meetings', { query: { before }, signal })
  },

  create(meeting: MeetingCreate): Promise<MeetingDetail> {
    return request<MeetingDetail>('/meetings', { method: 'POST', body: meeting })
  },
}
