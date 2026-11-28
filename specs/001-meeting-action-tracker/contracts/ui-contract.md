# UI Contract: Meeting Action Tracker (MVP)

**Date**: 2026-11-28 | **API contract**: [openapi.yaml](openapi.yaml)

## Routes

| Path | Screen | Needs a name | API calls |
|------|--------|--------------|-----------|
| `/enter` | Name entry | No | `POST /people` |
| `/` | Redirects to `/calendar` | Yes | none |
| `/calendar?month=YYYY-MM` | Shared calendar and create dialog | Yes | `GET /meetings`, `POST /meetings` |
| `/meetings/:meetingId` | Meeting details | Yes | `GET /meetings/{id}`, task writes |
| `/my-tasks` | My Tasks board | Yes | `GET /my-tasks`, `PUT /tasks/{id}/status` |
| `/previous-meetings` | Previous Meetings | Yes | `GET /previous-meetings` |
| anything else | Not found, with a link to the calendar | Yes | none |

- Without a name, a protected route redirects to `/enter` and returns there after entry.
- A missing or invalid `month` means the current month.
- A `meetingId` that is not a positive integer shows Not found without calling the API.
- Navigation shows exactly Calendar, My Tasks, and Previous Meetings.

## Screen states

| Screen | Loading | Empty | Error |
|--------|---------|-------|-------|
| Name entry | Continue disabled | not applicable | Message under the field; text kept |
| Calendar | Grid with loading indicator | Grid without meetings | Message and Retry |
| Create dialog | Create disabled | not applicable | Field messages; all input kept |
| Meeting details | Loading indicator | "No tasks yet" | Not found, or message and Retry |
| My Tasks | Loading indicator | "No tasks" per column | Message and Retry; failed move rolled back |
| Previous Meetings | Loading indicator | "No past meetings yet" | Message and Retry |

A successful write is confirmed by the updated content and a short announced notice.

## Error handling

| Response | UI behaviour |
|----------|--------------|
| `NAME_REQUIRED` | Clear the stored name and go to `/enter` |
| 422 with details | Show each message beside its field |
| 403 | Show the message and reload the affected data |
| 404 on a task | Say the task no longer exists and reload |
| 404 on a meeting | Not found screen |
| 409, 500, 503, network failure | Say the change was not saved; offer retry; keep input |

## Layout

| Element | Wider than 720px | 720px and narrower |
|---------|------------------|--------------------|
| Navigation | Top bar | Fixed bottom bar |
| Calendar cell | Meeting titles, two then "+N more" | Markers or count |
| Select a date | Opens create dialog for that date | Opens day list with meetings and Create |
| Open a meeting | Select its title | Select it in the day list |
| My Tasks | Three columns side by side | Columns stacked |
| Dialogs | Centred | Full-width sheet |

On wider screens "+N more" opens the same day list. A "+ New Meeting" button opens the create dialog
with an empty date at every width. Days outside the shown month are dimmed and inactive.

## Interaction and accessibility

- Date buttons, meeting links, and status selects are separate controls; none is nested in another.
- Dragging starts from a card's drag handle, so selecting a card still opens its meeting and
  vertical scrolling still works on touch screens.
- Every status is shown with a text label as well as a color.
- Dialogs keep focus inside, close with Escape, and return focus to the control that opened them.
- Touch targets are at least 44px.
- Save buttons and the affected task's controls are disabled while a write is in progress.
