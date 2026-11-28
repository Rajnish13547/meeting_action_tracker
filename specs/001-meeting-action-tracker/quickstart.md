# Quickstart and Validation: Meeting Action Tracker (MVP)

**Date**: 2026-11-28 | **Plan**: [plan.md](plan.md)

This guide proves the finished application works. Results from the implementation run are recorded
at the end.

## Prerequisites

- Node.js 24.14.1 or a later 24.x release, with npm
- uv, with Python 3.12 (`uv python install 3.12` if missing)
- A current desktop browser, and optionally a phone on the same trusted network

## Set up and run

Backend, from the repository root:

```bash
cd backend
uv sync
cp .env.example .env
uv run uvicorn app.main:app --reload --port 8000
```

Frontend, in a second terminal:

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
```

Open <http://localhost:5173>. API documentation is at <http://127.0.0.1:8000/docs>.

## Automated checks

All must pass.

```bash
# in backend/
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
```

```bash
# in frontend/
npm run test
npm run lint
npm run format:check
npm run typecheck
npm run build
npm run gen:api:check   # backend must be running; fails if generated types are out of date
```

## Validation scenarios

### 1. End-to-end walkthrough (SC-003)

Use two tabs. Each tab keeps its own name.

| Step | Action | Expected |
|------|--------|----------|
| 1 | Tab A: enter "Sheba" | Calendar for the current month |
| 2 | Go to September 2026, select the 10th | Form with that date and "Sheba" listed |
| 3 | Create "Project Discussion" with Rahul and John | Meeting details open |
| 4 | Add three tasks, one each for Rahul, Sheba, John | All To Do; count is 3 |
| 5 | Tab B: enter "rahul" | Name shown as "Rahul" |
| 6 | Open September 2026 | The meeting is on the 10th |
| 7 | Open the meeting | No add, edit, or delete controls; only Rahul's task has a status control |
| 8 | Open My Tasks | Only Rahul's task |
| 9 | Drag it to In Progress, then choose Completed | Moves each time |
| 10 | Tab A: reload the meeting | Rahul's task shows Completed |
| 11 | Open Previous Meetings in both tabs | Meeting listed with 3 tasks, as its date is past |

### 2. Rules are enforced without the interface (SC-005)

With the backend running, create a meeting and a task, then note the `id` values returned.

```bash
API=http://127.0.0.1:8000/api

curl -s -X POST $API/meetings -H 'X-Person-Name: Sheba' -H 'Content-Type: application/json' \
  -d '{"title":"Rule check","date":"2026-09-10","attendees":["Sheba","Rahul"]}'

MEETING_ID=...   # meeting id from the response
RAHUL_ID=...     # Rahul's id from "attendees"

curl -s -X POST $API/meetings/$MEETING_ID/tasks -H 'X-Person-Name: Sheba' \
  -H 'Content-Type: application/json' -d "{\"title\":\"Slides\",\"assigneeId\":$RAHUL_ID}"

TASK_ID=...      # task id from the response
```

| Attempt | Command change | Expected |
|---------|----------------|----------|
| Creator changes Rahul's status | `PUT /tasks/$TASK_ID/status` as Sheba with `{"status":"COMPLETED"}` | 403 `NOT_TASK_ASSIGNEE` |
| Non-creator adds a task | Repeat the task request as Rahul | 403 `NOT_MEETING_CREATOR` |
| Assignee is not an attendee | `"assigneeId": 999999` as Sheba | 422 `ASSIGNEE_NOT_ATTENDEE` |
| Missing title | Create a meeting with only `date` | 422 |
| Unknown status | `{"status":"DONE"}` as Rahul | 422 |
| No name | Any request without the header | 422 `NAME_REQUIRED` |
| Allowed change | `{"status":"IN_PROGRESS"}` as Rahul | 200 |

After the rejected attempts, `GET /meetings/$MEETING_ID` must show one task, still To Do until the
allowed change.

### 3. Data is central and lasting

1. Reload a tab and open a second browser: both show the same meetings and statuses. Restart the
   backend: the data is cleared.
2. Inspect the browser's storage: only `mat.personName` is present for MAT.

### 4. Failure handling

1. Stop the backend, then change a status: the task returns to its previous status and a message
   says the change was not saved.
2. Submit the create form while stopped: an error appears and the input remains.
3. Restart the backend and choose Retry: the screen loads, with no earlier data.

### 5. Lists and names

- A meeting dated today or later appears on the calendar but not in Previous Meetings.
- A past meeting you neither attend nor created is absent from your Previous Meetings.
- Adding "Rahul" and " rahul " to one meeting lists one attendee.
- A name with accents or non-Latin characters works for entry, attendance, and My Tasks.

### 6. Second device

Run `npm run dev -- --host` and open the network address it prints on a phone. A change on one
device appears on the other after reload. Anyone on that network can use MAT under any name, so do
this only on a trusted network, and restart without `--host` afterwards.

### 7. Desktop and mobile (SC-008)

At 360px and 1280px wide, repeat scenario 1 and confirm every item in the
[UI contract](contracts/ui-contract.md), with no sideways scrolling. At 360px use touch only. On
desktop, repeat the main actions with the keyboard only.

### 8. Volume (SC-007)

Start a fresh backend, fill it through the API, then load it. Restarting the backend clears it.

```bash
# in backend/
uv run uvicorn app.main:app --port 8000
# in another terminal, in backend/
uv run python -m scripts.seed_volume --meetings 500 --tasks 2000
uv run python -m scripts.load_check --people 50
```

The load check runs for five minutes. By default each person sends one request every 5 seconds and
20% of requests are writes; change this with `--duration`, `--think-time`, and `--write-ratio`.

Expected: at least 95% of reads and writes complete within 2 seconds, with no errors. Open each
screen once against this data and confirm it appears within 2 seconds.

### 9. Usability (SC-001, SC-002, SC-009)

Ask a few first-time people to enter a name, create a meeting with three attendees and three tasks,
and change a task's status. Time the steps against the success criteria.

## Results of the implementation run (2026-11-28)

These were recorded before data moved from SQLite to memory (constitution 2.0.0).

Run on one macOS machine. Browser checks used headless Google Chrome with a temporary profile,
driven by script, at 360px (emulated touch) and desktop widths.

| Check | Result |
|-------|--------|
| Automated checks, including a clean copy installed from the lock files | Pass: 271 backend and 103 frontend tests; lint, format, type checks, and build |
| Scenarios 1 to 5 against the production build, clean database | Pass: 45 checks |
| Scenario 7, headless Chrome only | Pass for layout, touch targets, drag by mouse, emulated touch, and keyboard, and visible keyboard focus |
| Scenario 6, second device | **Not run** |
| Scenario 7 on a physical phone | **Not run** |
| Scenario 9, first-time people | **Not run** |

### Scenario 8: volume (500 meetings, 2,000 tasks, 50 simulated people)

Load: each person sent one request every 5 seconds, 20% writes, as SC-007 defines "active". These
are also the tool's defaults.

| Run | Requests | 95th percentile reads / writes | Errors | Result |
|-----|----------|--------------------------------|--------|--------|
| 1, direct to backend, 300 s | 3,032 plus 13 failed | 17 ms / 18 ms | 13 connection resets | Fail |
| 2, direct to backend, 300 s | 3,045 | 17 ms / 17 ms | 0 | Pass |
| 3, through the frontend server, 120 s | 1,247 | 260 ms / 17 ms | 0 | Pass |

Cause of run 1: the load tool reused connections that had been idle for about 5 seconds, which is
when the server closes them. A separate probe reproduced failures at that interval and none at 4 or
6 seconds. The tool now drops idle connections after 2 seconds. A client placed directly in front of
the backend that reuses idle connections would need the same care, or a longer server
`--timeout-keep-alive`.

Screens opened during runs 1 and 2 (calendar, My Tasks, Previous Meetings, meeting details) each
showed their content in under 0.3 seconds on the same machine.

## Results after the move to in-memory storage (2026-11-28)

| Check | Result |
|-------|--------|
| Automated checks | Pass: 256 backend and 113 frontend tests; lint, format, type checks, and build |
| Scenario 8, 500 meetings, 2,000 tasks, 50 people, 300 s | Pass: 3,049 requests, no errors; 95th percentile 11 ms reads, 10 ms writes |
| Demo walkthrough with frontend and backend on separate addresses (CORS), Chrome and Firefox | Pass: 8 checks, run locally |

Screens were not opened by hand against the volume data in this run.
