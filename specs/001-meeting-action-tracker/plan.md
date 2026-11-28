# Implementation Plan: Meeting Action Tracker (MVP)

**Branch**: `001-meeting-action-tracker` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-meeting-action-tracker/spec.md`

## Summary

MAT is a shared workspace where people identify themselves by name, create meetings on a common
calendar, assign tasks to attendees, and track task status. It is planned as two separate
applications: a React single-page app and a FastAPI service that holds all data in memory. They
communicate through a small REST API (ten operations). The service enforces every business rule,
and tells the app which controls the current name
may use, so rules are not re-implemented in the browser.

The stack is React and FastAPI with an in-memory store, as the constitution requires. The
frontend and backend are both deployed to Render; see
[research.md](research.md#0-technology-stack).

## Technical Context

**Language/Version**: Python 3.12 (backend); TypeScript 5.9.3 on Node.js 24.14.1 (frontend)

**Primary Dependencies**: FastAPI, Pydantic, Uvicorn; React 19, React Router,
TanStack Query, dnd-kit, Vite. Exact versions are in
[research.md](research.md#1-versions-and-compatibility).

**Storage**: In memory in the backend process; cleared on restart

**Testing**: pytest with the FastAPI test client; Vitest, React Testing Library, and MSW

**Target Platform**: Backend on a local macOS, Linux, or Windows machine; current desktop and
mobile browsers

**Project Type**: Web application (separate frontend and backend)

**Performance Goals**: 95% of screens and saves complete within 2 seconds (SC-007)

**Constraints**: No authentication; online only; no live push; usable from 360px wide

**Scale/Scope**: 500 meetings, 2,000 tasks, 50 people active at once; 6 screens

## Constitution Check

*GATE: Evaluated before Phase 0 and again after Phase 1 design. Constitution v2.0.0.*

| Principle | How the plan complies | Before | After |
|-----------|-----------------------|--------|-------|
| I. Separation | `frontend/` and `backend/` with own dependencies and tests; REST only; backend serves no UI | Pass | Pass |
| II. React components and services | Function components; all HTTP in `src/api`, enforced by lint | Pass | Pass |
| III. Layered backend | Router, service, repository; wiring in one module; import test; lazy loading refused | Pass | Pass |
| IV. In-memory store | One store in one process; locked, atomic writes; restart loss documented | Pass | Pass |
| V. No browser storage as source | Only the current name in `sessionStorage`; cache reconciled and rolled back; no offline queue | Pass | Pass |
| VI. Name identification | `X-Person-Name` header; one normalization module; no tokens or roles | Pass | Pass |
| VII. REST and DTOs | Pydantic request and response models; one error shape; contract test | Pass | Pass |
| VIII. Backend rules | Every rule mapped in [data-model.md](data-model.md#where-each-rule-is-enforced) | Pass | Pass |
| IX. Responsive and accessible | 720px breakpoint; tap and keyboard status control; manual checks at 360px and 1280px | Pass | Pass |
| X. Maintainable code | Strict TypeScript, ESLint, Prettier, Ruff, mypy; configuration from environment | Pass | Pass |
| XI. Rules inviolable | BR-01 to BR-13 mapped; no out-of-scope capability planned | Pass | Pass |
| XII. Testing | Rule, endpoint, workflow, database, and UI tests listed below | Pass | Pass |
| Stack and workflow | Matches the stack table; versions locked; Spec Kit sequence followed | Pass | Pass |

**Result**: Both gates pass with no violations.

**Revision 2026-11-28**: `/speckit-analyze` found three gaps that this table had marked as passing.
They are resolved in this plan and in tasks.md: services now validate every business rule
(principle VIII); each user story verifies 360px and 1280px and updates documentation before it is
complete (definition of done); and `GET /my-tasks` has failure tests (principle XII).

## Project Structure

### Documentation (this feature)

```text
specs/001-meeting-action-tracker/
├── spec.md
├── plan.md              # This file
├── research.md          # Decisions and versions
├── data-model.md        # Tables, constraints, rule enforcement
├── quickstart.md        # Setup and validation guide
├── contracts/
│   ├── openapi.yaml     # REST API contract
│   └── ui-contract.md   # Routes, screen states, layout
├── checklists/
│   └── requirements.md
└── tasks.md             # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── pyproject.toml, uv.lock, .env.example
├── scripts/                     # seed_volume.py, load_check.py
├── app/
│   ├── main.py                  # Application factory
│   ├── core/                    # config, store, unit_of_work, errors
│   ├── domain/                  # names, text rules, TaskStatus
│   ├── models/                  # person, meeting, task
│   ├── repositories/            # person, meeting, task
│   ├── services/                # actor, person, meeting, task, results
│   ├── schemas/                 # common, person, meeting, task
│   └── api/
│       ├── dependencies.py      # Header decoding and wiring
│       ├── error_handlers.py
│       ├── mappers.py           # Service results to response models
│       └── routers/             # people, meetings, tasks
└── tests/
    ├── unit/                    # Domain rules and services
    ├── api/                     # Every endpoint, success and failure
    ├── workflow/                # End-to-end scenario
    ├── store/                   # Atomic writes, concurrency, restart
    └── architecture/            # Layer import rules, OpenAPI contract

frontend/
├── package.json, package-lock.json, vite.config.ts, tsconfig.json
├── eslint.config.js, .prettierrc, .env.example, index.html
├── scripts/                     # gen-api.mjs
└── src/
    ├── main.tsx
    ├── app/                     # App, routes, queryClient
    ├── api/                     # httpClient, ApiError, people/meetings/tasks APIs, schema.d.ts
    ├── features/
    │   ├── identity/
    │   ├── calendar/
    │   ├── meetings/
    │   ├── tasks/
    │   └── my-tasks/
    ├── components/              # Shared interface pieces
    ├── lib/                     # date, names, limits, personSession, avatarColor, useMediaQuery
    ├── styles/                  # tokens.css, global.css
    └── test/                    # setup, mock server, render helper
```

Frontend tests sit beside the code they test as `*.test.ts` and `*.test.tsx`.

**Structure Decision**: Web application layout. The backend is organized by layer to make the
required call direction visible; the frontend is organized by feature, with HTTP isolated in
`api/`.

## Architecture Overview

```mermaid
flowchart LR
    subgraph Browser
        C[Components] --> H[Feature hooks] --> A[API services]
    end
    A -- "JSON over /api" --> R[Routers]
    subgraph Backend
        R --> S[Services] --> P[Repositories]
    end
    P --> D[In-memory store]
```

In development the Vite server forwards `/api` to the backend on port 8000. When deployed, the
frontend host forwards `/api` to the backend in the same way.

## Frontend Design

### Components

| Feature | Components | Responsibility |
|---------|------------|----------------|
| identity | `NameEntryPage`, `PersonProvider`, `RequirePerson` | Name entry, current name, route protection |
| calendar | `CalendarPage`, `CalendarToolbar`, `MonthGrid`, `DayCell`, `DayDialog` | Month view, navigation, date selection |
| meetings | `CreateMeetingDialog`, `AttendeeInput`, `MeetingDetailsPage`, `MeetingHeader`, `PreviousMeetingsPage`, `MeetingListItem` | Meeting screens |
| tasks | `TaskList`, `TaskRow`, `TaskForm`, `StatusControl` | Tasks in a meeting; shared status control |
| my-tasks | `MyTasksPage`, `KanbanBoard`, `StatusColumn`, `TaskCard` | Status board and dragging |
| shared | `AppShell`, `TopBar`, `BottomNav`, `Avatar`, `Dialog`, `ConfirmDialog`, `LoadingState`, `ErrorState`, `EmptyState`, `Notice` | Layout and feedback |

### API services and hooks

| Service | Functions | Hooks that use it |
|---------|-----------|-------------------|
| `peopleApi` | `enterName` | `useEnterName` |
| `meetingsApi` | `list`, `get`, `create`, `listPrevious` | `useCalendarMeetings`, `useMeeting`, `useCreateMeeting`, `usePreviousMeetings` |
| `tasksApi` | `create`, `update`, `remove`, `setStatus`, `listMine` | `useTaskMutations`, `useChangeTaskStatus`, `useMyTasks` |

`httpClient` is the only caller of `fetch`. It prefixes `VITE_API_BASE_URL` (default `/api`), adds
the encoded name header, and turns every failure, including network failure, into one `ApiError`.
Request and response types come from the generated `schema.d.ts`.

### Routing

Routes, redirects, and per-screen states are defined in
[contracts/ui-contract.md](contracts/ui-contract.md). The shown month lives in the address, so
going back from a meeting returns to the same month.

### Session and state

| State | Holder |
|-------|--------|
| Current name | `PersonProvider`, mirrored to `sessionStorage` key `mat.personName` |
| Server data | TanStack Query; keys include the current name |
| Month shown | Address query parameter |
| Dialogs and form input | Local component state |

- Name entry calls the backend and stores the saved spelling it returns.
- Switching names clears the stored name and the whole query cache, then opens `/enter`.
- Data is refetched when a screen opens and when the window regains focus.
- Writes never queue offline and are never retried automatically.

### Calendar

`lib/date.ts` builds a Sunday-first grid and handles `YYYY-MM-DD` strings in local terms only.
`CalendarPage` requests the first to last day of the shown month. "Today" is the device's local
date, also sent as `before` for Previous Meetings.

### Meeting screens

- **Create**: title, date, and attendee chips with the current name pre-listed. Duplicate names are
  skipped in the form; the backend decides finally. On success, open the new meeting.
- **Details**: header, attendees, tasks. When `canManageTasks` is true, show add, edit, and delete;
  the assignee list contains only attendees and starts unselected; delete asks for confirmation.
  Each task shows `StatusControl` when `canChangeStatus` is true, otherwise a status label.
- **Previous**: list from the backend, with an empty state.

### My Tasks board

`useChangeTaskStatus` serves the board and meeting details: cancel pending reads, apply the new
status at once, send it, restore the old value and show a message on failure, then reload. The
card's controls are disabled while its save is pending. Dropping calls the pure function
`resolveDrop`, which ignores a drop outside a column or on the current column. Sensors cover
pointer, touch with a press delay, and keyboard.

### Responsive layout

Colors, radius, and shadow are CSS custom properties (spec FR-034). One breakpoint at 720px
switches the layouts listed in the UI contract. The layout is fluid down to 360px.

## Backend Design

### Layers and dependency rules

| Layer | Modules | May use | Must not use |
|-------|---------|---------|--------------|
| Controller | `api/routers`, `api/mappers` | schemas, services | repositories, the store |
| Service | `services` | repositories, domain, unit of work | FastAPI, HTTP types, the store |
| Repository | `repositories` | models, the store | services, FastAPI, business rules |

`api/dependencies.py` is the single place that constructs repositories and services. An
architecture test checks these import rules.

### Controllers (REST endpoints)

| Method and path (under `/api`) | Router | Service call | Success |
|--------------------------------|--------|--------------|---------|
| `POST /people` | people | `PersonService.enter` | 200 or 201 |
| `GET /meetings?from&to` | meetings | `MeetingService.list_between` | 200 |
| `POST /meetings` | meetings | `MeetingService.create` | 201 |
| `GET /meetings/{meetingId}` | meetings | `MeetingService.get` | 200 |
| `GET /previous-meetings?before` | meetings | `MeetingService.list_previous` | 200 |
| `POST /meetings/{meetingId}/tasks` | tasks | `TaskService.create` | 201 |
| `PATCH /tasks/{taskId}` | tasks | `TaskService.update` | 200 |
| `DELETE /tasks/{taskId}` | tasks | `TaskService.delete` | 204 |
| `PUT /tasks/{taskId}/status` | tasks | `TaskService.change_status` | 200 |
| `GET /my-tasks` | tasks | `TaskService.list_for` | 200 |

**Attendees** have no endpoints of their own. They are written by `POST /meetings` and read with
meeting details, because the specification fixes the attendee list at creation.

Full schemas and error codes: [contracts/openapi.yaml](contracts/openapi.yaml).

### Services

- `PersonService`: find or create a person by matching key.
- `MeetingService`: validate and create meetings with their attendees in one transaction; calendar,
  detail, and previous lists; set `canManageTasks`.
- `TaskService`: all task writes and My Tasks; creator and assignee checks; set `canChangeStatus`.

Both `PersonService` and `MeetingService` use one shared "ensure person" function in the service
layer. Services receive the raw acting name as text, never a request object. Every operation first
calls `resolve_actor` (`services/actor.py`), which applies the name rules and returns an `Actor`
(display name and key). The controller layer only percent-decodes the header (constitution VIII).

Checks run in this order: record exists (404), actor allowed (403), input valid for that record
(422). Request shape is rejected earlier by the framework (422).

### Repositories

| Repository | Operations |
|------------|------------|
| `PersonRepository` | get by key, add |
| `MeetingRepository` | add with attendees, get, list between dates, list previous for a person |
| `TaskRepository` | add, get, save, delete, list for a meeting or assignee |

### DTOs and entities

| Entity | Request models | Response models |
|--------|----------------|-----------------|
| Person | `PersonCreate` | `Person` |
| Meeting, Attendance | `MeetingCreate` | `MeetingSummary`, `MeetingList`, `MeetingDetail` |
| Task | `TaskCreate`, `TaskUpdate`, `TaskStatusUpdate` | `Task`, `MyTask`, `MyTaskList` |
| all | none | `ErrorResponse` |

Entities are immutable Python dataclasses described in [data-model.md](data-model.md) and never cross the API.

### Validation

| Level | Checks |
|-------|--------|
| Request models | Request shape: presence, types, strict dates, status values, ID bounds, no unknown fields |
| Domain functions, called by services | Trimming, length limits, name normalization, status values |
| Services | Every business rule: acting name, title and date, status, permissions, attendee membership, list rules |

Length limits are defined once in `domain`.

### Exception handling

| Source | Status | Code |
|--------|--------|------|
| `InvalidInputError` | 422 | specific code |
| `ForbiddenError` | 403 | specific code |
| `NotFoundError` | 404 | specific code |
| Request validation | 422 | `VALIDATION_ERROR`, or `NAME_REQUIRED` for a missing name header |
| Unknown route or method | 404, 405 | `NOT_FOUND`, `METHOD_NOT_ALLOWED` |
| Anything else | 500 | `INTERNAL_ERROR`, logged, no internal detail returned |

A failed write rolls back, leaving data unchanged.

### Configuration

| Variable | Used by | Default |
|----------|---------|---------|
| `MAT_CORS_ORIGINS` | backend | empty; comma-separated frontend origins allowed to call the API |
| `VITE_API_BASE_URL` | frontend | `/api` |
| `MAT_PROXY_TARGET` | Vite server | `http://127.0.0.1:8000` |

Each application has an `.env.example`. `.env` files are ignored by version control.

## Testing Strategy

| Area | Coverage |
|------|----------|
| Domain and services | Name matching, text limits, attendee list rules |
| API | Every operation: success, response shape, saved effect, and each error code |
| Business rules | Allowed and rejected cases for BR-01 to BR-13; rejected requests change nothing |
| Workflow | The end-to-end walkthrough from name entry to the creator seeing Completed |
| Store | Rollback of a failed write, IDs never reused, empty after restart, competing writes |
| Architecture | Layer import rules; generated OpenAPI matches the contract |
| Frontend | Name entry, meeting creation, task assignment, My Tasks filtering, status changes by select and drop handler, rollback, error display, switching names |
| Manual | Drag on desktop and touch, 360px and 1280px, keyboard use, second device |
| Performance | Seeded volume with 50 concurrent simulated people |

Run instructions and scenarios: [quickstart.md](quickstart.md).

## Deployment

| Part | Host | Settings |
|------|------|----------|
| Backend | Render web service, root `backend/` | `uv sync --frozen --no-dev`; start Uvicorn with one worker |
| Frontend | Render static site, root `frontend/` | `npm ci && npm run build`, publish `dist`; rewrite `/api/*` to the backend, then `/*` to `/index.html` |

A frontend hosted elsewhere can instead set `VITE_API_BASE_URL`, with its address listed in
`MAT_CORS_ORIGINS`. Render's free tier sleeps when idle; the next start has an empty store.

## Complexity Tracking

No constitution violations, so no entries.
