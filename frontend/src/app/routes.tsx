import { Navigate, Route, Routes } from 'react-router'

import { AppShell } from '../components/AppShell'
import { CalendarPage } from '../features/calendar/CalendarPage'
import { NameEntryPage } from '../features/identity/NameEntryPage'
import { RequirePerson } from '../features/identity/RequirePerson'
import { MeetingDetailsPage } from '../features/meetings/MeetingDetailsPage'
import { PreviousMeetingsPage } from '../features/meetings/PreviousMeetingsPage'
import { MyTasksPage } from '../features/my-tasks/MyTasksPage'
import { NotFoundPage } from './NotFoundPage'

/** Routes from contracts/ui-contract.md. */
export function AppRoutes() {
  return (
    <Routes>
      <Route path="/enter" element={<NameEntryPage />} />
      <Route element={<RequirePerson />}>
        <Route element={<AppShell />}>
          <Route index element={<Navigate to="/calendar" replace />} />
          <Route path="calendar" element={<CalendarPage />} />
          <Route path="meetings/:meetingId" element={<MeetingDetailsPage />} />
          <Route path="my-tasks" element={<MyTasksPage />} />
          <Route path="previous-meetings" element={<PreviousMeetingsPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  )
}
