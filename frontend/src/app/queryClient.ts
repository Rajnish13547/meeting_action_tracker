import { MutationCache, QueryCache, QueryClient } from '@tanstack/react-query'

import { ApiError, isClientError } from '../api/errors'
import { clearPersonName } from '../lib/personSession'

/** Query keys start with the current name, so one person's data is never shown to another. */
export const queryKeys = {
  all: (person: string) => [person] as const,
  meetings: (person: string, from: string, to: string) => [person, 'meetings', from, to] as const,
  meeting: (person: string, meetingId: number) => [person, 'meeting', meetingId] as const,
  anyMeeting: (person: string) => [person, 'meeting'] as const,
  myTasks: (person: string) => [person, 'my-tasks'] as const,
  previousMeetings: (person: string, before: string) =>
    [person, 'previous-meetings', before] as const,
}

function returnToNameEntry(error: unknown) {
  if (error instanceof ApiError && error.code === 'NAME_REQUIRED') clearPersonName()
}

export function createQueryClient({ retry = true }: { retry?: boolean } = {}): QueryClient {
  return new QueryClient({
    queryCache: new QueryCache({ onError: returnToNameEntry }),
    mutationCache: new MutationCache({ onError: returnToNameEntry }),
    defaultOptions: {
      queries: {
        // Refetch whenever a screen opens or the window regains focus (spec FR-029).
        staleTime: 0,
        // 'always': fail at once when offline instead of pausing and replaying later.
        networkMode: 'always',
        retry: (failures, error) => retry && !isClientError(error) && failures < 1,
      },
      mutations: { networkMode: 'always', retry: false },
    },
  })
}
