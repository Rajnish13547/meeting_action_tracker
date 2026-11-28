---

description: "Task list for the Meeting Action Tracker (MVP)"
---

# Tasks: Meeting Action Tracker (MVP)

**Input**: Design documents from `/specs/001-meeting-action-tracker/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md),
[data-model.md](data-model.md), [contracts/openapi.yaml](contracts/openapi.yaml),
[contracts/ui-contract.md](contracts/ui-contract.md), [quickstart.md](quickstart.md), and
`.specify/memory/constitution.md`

**Tests**: Included. Constitution principle XII requires tests for every business rule, every API
operation, the critical workflow, and the main screens.

**Organization**: Tasks are grouped by user story. Paths are relative to the repository root.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel with neighboring [P] tasks (different files, and no dependency on an
  unfinished task other than those noted under Dependencies)
- **[Story]**: The user story from spec.md (US1 to US5)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the two applications with locked dependencies and quality tools

- [X] T001 [P] Create `.gitignore` excluding `node_modules/`, `dist/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `.env`, `backend/data/`, and `*.db*`
- [X] T002 Create the uv project in `backend/pyproject.toml` and `backend/.python-version` (Python 3.12) with the exact backend versions in research.md section 1 (httpx2, pytest, ruff, mypy, pyyaml as dev dependencies), add empty packages under `backend/app/` as laid out in plan.md "Source Code", and run `uv sync` to produce `backend/uv.lock`
- [X] T003 Configure Ruff (lint and format), strict mypy for `app`, and pytest in `backend/pyproject.toml`
- [X] T004 [P] Create `frontend/package.json` with the exact frontend versions in research.md section 1, `@dnd-kit/utilities` 3.2.2, and the scripts `dev`, `build`, `preview`, `test`, `lint`, `format`, `format:check`, `typecheck`, `gen:api`, `gen:api:check`; run `npm install` to produce `frontend/package-lock.json`
- [X] T005 [P] Create strict TypeScript settings in `frontend/tsconfig.json`, plus `frontend/index.html` (with viewport meta tag and title "Meeting Action Tracker") and a minimal `frontend/src/main.tsx`
- [X] T006 [P] Configure ESLint in `frontend/eslint.config.js` (typescript-eslint, React hooks and refresh rules, and a rule forbidding the global `fetch` everywhere except `frontend/src/api/`) and Prettier in `frontend/.prettierrc`
- [X] T007 [P] Create `frontend/vite.config.ts` with the React plugin, a dev and preview proxy sending `/api` to `MAT_PROXY_TARGET` (default `http://127.0.0.1:8000`), and Vitest settings (jsdom, setup file `src/test/setup.ts`)
- [X] T008 [P] Create `backend/.env.example` and `frontend/.env.example` with the variables and defaults in plan.md "Configuration", and a `README.md` with setup and run instructions that every user story keeps current

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database, domain rules, error handling, and shared frontend pieces

**CRITICAL**: No user story work can begin until this phase is complete

### Backend

- [X] T009 [P] Implement settings in `backend/app/core/config.py` with pydantic-settings: `MAT_DATABASE_URL`, defaulting to `backend/data/mat.db` resolved independently of the working directory, creating the parent directory
- [X] T010 Implement the engine and session factory in `backend/app/core/database.py` following research.md section 4: per-connection pragmas, driver `isolation_level=None`, and an explicit `BEGIN` or `BEGIN IMMEDIATE` chosen by an execution option
- [X] T011 Implement the unit of work in `backend/app/core/unit_of_work.py` following research.md section 5: a write transaction starts with `BEGIN IMMEDIATE`, services call `commit`, and any exception rolls back
- [X] T012 [P] Define `DomainError`, `InvalidInputError`, `ForbiddenError`, and `NotFoundError` (each with code, message, and field details) in `backend/app/core/errors.py`
- [X] T013 [P] Implement name parsing, display name, match key, and the `Actor` value object in `backend/app/domain/names.py` per data-model.md "Name rules" (data-model.md `Person.name`; data-model.md `Person.name_key`), raising `NAME_REQUIRED` for blank names and `INVALID_NAME` for other rule failures
- [X] T014 [P] Define shared length constants and title validation in `backend/app/domain/text.py` (data-model.md `Meeting.title`; data-model.md `Task.title`), raising `VALIDATION_ERROR` with the field name `title`
- [X] T015 [P] Define the `TaskStatus` enumeration and a parsing function used by services in `backend/app/domain/status.py` (data-model.md `Task.status`)
- [X] T016 Create the declarative base with a constraint naming convention in `backend/app/models/base.py`
- [X] T017 [P] Create the `Person` model in `backend/app/models/person.py` (data-model.md `Person.id`; data-model.md `Person.name`; data-model.md `Person.name_key`)
- [X] T018 [P] Create the `Meeting` model in `backend/app/models/meeting.py` with its indexes and relationships set to `lazy="raise"` (data-model.md `Meeting.id`; data-model.md `Meeting.title`; data-model.md `Meeting.meeting_date`; data-model.md `Meeting.creator_id`)
- [X] T019 [P] Create the `Attendance` model in `backend/app/models/attendance.py` with its composite key, index, and `lazy="raise"` relationships (data-model.md `Attendance.meeting_id`; data-model.md `Attendance.person_id`; data-model.md `Attendance.position`)
- [X] T020 [P] Create the `Task` model in `backend/app/models/task.py` with the composite foreign key to `meeting_attendees`, indexes, and `lazy="raise"` relationships (data-model.md `Task.id`; data-model.md `Task.meeting_id`; data-model.md `Task.assignee_id`; data-model.md `Task.title`; data-model.md `Task.status`)
- [X] T021 Set up Alembic in `backend/alembic.ini` and `backend/migrations/env.py`, using the application engine factory and settings, with batch mode enabled
- [X] T022 Write the initial migration creating all four tables, constraints, and indexes in `backend/migrations/versions/0001_initial.py`, then confirm `uv run alembic upgrade head` succeeds on an empty database
- [X] T023 [P] Implement the shared DTOs in `backend/app/schemas/common.py`: camelCase base model, request base rejecting unknown fields, strict `YYYY-MM-DD` date type, ID type bounded to 1 through 2^63-1, `Person` response, `ErrorResponse`, and reusable error `responses` declarations matching contracts/openapi.yaml
- [X] T024 Implement all exception handlers in `backend/app/api/error_handlers.py` per plan.md "Exception handling", including `NAME_REQUIRED` for a missing name header
- [X] T025 Implement wiring in `backend/app/api/dependencies.py`: settings, session, unit of work, and strict percent-decoding of the `X-Person-Name` header (research.md section 7) into the raw acting name; services, not this module, validate the name
- [X] T026 Implement `create_app(settings)` and the module-level `app` in `backend/app/main.py`, registering the error handlers and an `/api` router prefix
- [X] T027 Create test fixtures in `backend/tests/conftest.py`: temporary database file built with the Alembic migrations, application, test client, and a helper producing the encoded name header
- [X] T028 [P] Test name matching, whitespace collapsing, non-Latin and accented names, control characters, and length limits in `backend/tests/unit/test_domain.py`
- [X] T029 [P] Test migration from empty, every check, unique, and foreign key constraint, the non-attendee assignee refusal, and no reuse of deleted IDs in `backend/tests/database/test_schema.py`
- [X] T030 [P] Test the single error shape for 404 unknown route, 405, 409, 503, and 500 (using test-only routes) in `backend/tests/api/test_error_shape.py`
- [X] T031 [P] Test the layer import rules in plan.md "Layers and dependency rules" in `backend/tests/architecture/test_layers.py`, exempting only `app/api/dependencies.py`
- [X] T032 [P] Create a helper in `backend/tests/architecture/contract_helpers.py` that compares one generated OpenAPI operation (under `/api`) with contracts/openapi.yaml: parameters, status codes, request fields, and response fields

### Frontend

- [X] T033 [P] Create design tokens and base styles as CSS variables in `frontend/src/styles/tokens.css` and `frontend/src/styles/global.css`, imported by `frontend/src/main.tsx`
- [X] T034 [P] Implement get, set, and clear of the current name in `sessionStorage` key `mat.personName`, with change subscription, in `frontend/src/lib/personSession.ts`
- [X] T035 Implement `ApiError` in `frontend/src/api/errors.ts` and the only `fetch` caller in `frontend/src/api/httpClient.ts`, per plan.md "API services and hooks": base URL, encoded name header, JSON and 204 handling, and network failures mapped to `ApiError`
- [X] T036 [P] Implement type generation in `frontend/scripts/gen-api.mjs`, writing `frontend/src/api/schema.d.ts` from the running backend's `/openapi.json`; with `--check`, fail without writing if the file is out of date
- [X] T037 [P] Implement local-time `YYYY-MM-DD` utilities in `frontend/src/lib/date.ts`: today, parse, month parameter, month range, previous and next month, Sunday-first month grid, and "10 September 2026" formatting (research.md section 14)
- [X] T038 [P] Implement name comparison for form convenience in `frontend/src/lib/names.ts` and per-person color and initial in `frontend/src/lib/avatarColor.ts`
- [X] T039 [P] Create `LoadingState`, `ErrorState` (with Retry), `EmptyState`, and an announced `Notice` with its provider in `frontend/src/components/`
- [X] T040 [P] Create the accessible `Dialog` (focus kept inside, Escape closes, focus returned, full-width sheet at 720px and narrower) and `Avatar` in `frontend/src/components/`
- [X] T041 Configure TanStack Query in `frontend/src/app/queryClient.ts` per research.md section 11: `networkMode: 'always'`, stale immediately, no retry for 4xx or any write, a query key helper that includes the current name, and a global handler that clears the stored name on `NAME_REQUIRED`
- [X] T042 Create test support in `frontend/src/test/setup.ts`, `frontend/src/test/server.ts` (MSW), and `frontend/src/test/renderWithProviders.tsx`, with stubs for `matchMedia` and dialog methods if jsdom lacks them
- [X] T043 [P] Test month grids, year boundaries, and no day shifting in `frontend/src/lib/date.test.ts`
- [X] T044 [P] Test header encoding, error mapping, and network failure in `frontend/src/api/httpClient.test.ts`

**Checkpoint**: Backend tests pass, the app starts, and the frontend builds

---

## Phase 3: User Story 1 - Enter a name and share meetings on a calendar (Priority: P1) 🎯 MVP

**Goal**: Enter a name, browse the shared calendar, create a meeting, and open it from any session

**Independent Test**: In one session enter "Sheba" and create "Project Discussion" with Sheba,
Rahul, and John. In a second session enter "rahul": the name shows as "Rahul", and the meeting is
on the same date with the same details.

### Tests for User Story 1

> Write these first and confirm they fail before implementing

- [X] T045 [P] [US1] API tests for `POST /api/people` (201, 200 with first saved spelling, 422 codes, special characters stored intact) in `backend/tests/api/test_people.py`
- [X] T046 [P] [US1] API tests for create, detail, and range list in `backend/tests/api/test_meetings.py`: BR-02 to BR-05, attendee blank and duplicate handling, creator as sole attendee, creator omitted from a non-empty list, creator in body rejected, `INVALID_DATE_RANGE`, 404, missing name header, and nothing saved after rejection
- [X] T047 [P] [US1] Test that people and meetings remain after the application and engine are recreated in `backend/tests/database/test_persistence.py`
- [X] T048 [P] [US1] Contract tests for the four User Story 1 operations in `backend/tests/architecture/test_openapi_meetings.py`
- [X] T049 [P] [US1] Tests for name entry, blank name, saved spelling, redirect and return, and switching names clearing data in `frontend/src/features/identity/NameEntryPage.test.tsx`
- [X] T050 [P] [US1] Tests for current month, today highlight, previous and next, date selection, "+N more", loading and error with Retry in `frontend/src/features/calendar/CalendarPage.test.tsx`
- [X] T051 [P] [US1] Tests for pre-filled date and creator, attendee add and remove, field errors with input kept, single submission, and navigation on success in `frontend/src/features/meetings/CreateMeetingDialog.test.tsx`
- [X] T052 [P] [US1] Tests for meeting details, empty task state, not-found, and invalid ID in `frontend/src/features/meetings/MeetingDetailsPage.test.tsx`

### Backend for User Story 1

- [X] T053 [P] [US1] Implement get-by-key and add in `backend/app/repositories/person_repository.py`
- [X] T054 [P] [US1] Implement add with attendees, get with details, and list between dates (with task counts, fixed query count) in `backend/app/repositories/meeting_repository.py` per data-model.md "Main queries"
- [X] T055 [P] [US1] Create `MeetingView` and `TaskView` result types, including `can_manage_tasks` and `can_change_status`, in `backend/app/services/results.py`
- [X] T056 [US1] Implement `resolve_actor` in `backend/app/services/actor.py`, which every service operation calls to enforce BR-01, and the shared `ensure_person` function and `PersonService.enter` in `backend/app/services/person_service.py`
- [X] T057 [US1] Implement `create`, `get`, and `list_between` in `backend/app/services/meeting_service.py` per data-model.md "Input rules", validating the acting name, title, date, and attendees in the service (BR-01, BR-03, BR-04), in one write transaction for creation
- [X] T058 [P] [US1] Create `PersonCreate` in `backend/app/schemas/person.py`
- [X] T059 [P] [US1] Create `Task` response model in `backend/app/schemas/task.py`
- [X] T060 [US1] Create `MeetingCreate`, `MeetingSummary`, `MeetingList`, and `MeetingDetail` in `backend/app/schemas/meeting.py`
- [X] T061 [US1] Map service results to response models in `backend/app/api/mappers.py`
- [X] T062 [US1] Implement `POST /people` (200 or 201) in `backend/app/api/routers/people.py` and wire it in `backend/app/api/dependencies.py` and `backend/app/main.py`
- [X] T063 [US1] Implement `GET /meetings`, `POST /meetings` (with `Location`), and `GET /meetings/{meetingId}` in `backend/app/api/routers/meetings.py` and wire them in `backend/app/api/dependencies.py` and `backend/app/main.py`

### Frontend for User Story 1

- [X] T064 [US1] With the backend running, run `npm run gen:api` to generate `frontend/src/api/schema.d.ts`
- [X] T065 [P] [US1] Implement `enterName` in `frontend/src/api/peopleApi.ts`
- [X] T066 [P] [US1] Implement `list`, `get`, and `create` in `frontend/src/api/meetingsApi.ts`
- [X] T067 [US1] Implement `PersonProvider`, `RequirePerson`, `useEnterName`, and `NameEntryPage` in `frontend/src/features/identity/` per spec.md FR-001 to FR-004, usable from 360px; switching clears the whole query cache
- [X] T068 [US1] Create `AppShell`, `TopBar`, and `BottomNav` in `frontend/src/components/` and the 720px hook in `frontend/src/lib/useMediaQuery.ts`, with only Calendar, My Tasks, and Previous Meetings (bottom bar on narrow screens), the active item marked, the current name, and a switch action
- [X] T069 [US1] Define routes and redirects from contracts/ui-contract.md in `frontend/src/app/routes.tsx` and `frontend/src/app/App.tsx`, with a not-found page and temporary pages for My Tasks and Previous Meetings
- [X] T070 [US1] Implement `useCalendarMeetings`, `CalendarToolbar` (month navigation and "+ New Meeting"), `MonthGrid`, `DayCell`, `DayDialog`, and `CalendarPage` in `frontend/src/features/calendar/`, keeping the month in the address and following the wide-screen and narrow-screen behavior in contracts/ui-contract.md
- [X] T071 [US1] Implement `AttendeeInput`, `useCreateMeeting`, and `CreateMeetingDialog` in `frontend/src/features/meetings/` per plan.md "Meeting screens" and contracts/ui-contract.md "Screen states", announcing success with `Notice`
- [X] T072 [P] [US1] Implement status labels in `frontend/src/features/tasks/taskStatus.ts` and read-only `TaskList` and `TaskRow` in `frontend/src/features/tasks/`
- [X] T073 [US1] Implement `useMeeting`, `MeetingHeader`, and `MeetingDetailsPage` in `frontend/src/features/meetings/`, including attendees, task count, and a link back to the meeting's month, usable from 360px
- [X] T074 [US1] Run the "Automated checks" in quickstart.md, fix failures in `backend/` and `frontend/`, confirm the Independent Test above in two browser tabs, verify this story's screens at 360px and 1280px (no sideways scrolling, touch and keyboard), and update setup and API documentation in `README.md`

**Checkpoint**: The shared calendar works on its own and can be demonstrated

---

## Phase 4: User Story 2 - Meeting creator manages tasks (Priority: P2)

**Goal**: The creator adds, edits, reassigns, and deletes tasks; everyone else only reads them

**Independent Test**: As the creator, add, edit, reassign, and delete tasks. As another name, open
the same meeting: tasks are visible, no controls appear, and direct requests are rejected.

### Tests for User Story 2

- [X] T075 [P] [US2] API tests in `backend/tests/api/test_task_management.py`: BR-07, BR-08, BR-09, BR-11, edit keeps status, creator not attending can manage but not be assigned, unknown and null fields, 404 before 403 before 422, deleted task 404, special characters intact, and no change after rejection
- [X] T076 [P] [US2] Contract tests for create, update, and delete task in `backend/tests/architecture/test_openapi_task_management.py`
- [X] T077 [P] [US2] Tests for creator-only controls, attendee-only assignee choices, field errors, delete confirmation, single submission, and 403 and 404 reload in `frontend/src/features/tasks/TaskManagement.test.tsx`

### Implementation for User Story 2

- [X] T078 [US2] Implement add, get with meeting, creator, and attendees, and delete in `backend/app/repositories/task_repository.py`
- [X] T079 [US2] Add `TaskCreate` and `TaskUpdate` to `backend/app/schemas/task.py`, requiring at least one non-null field for updates
- [X] T080 [US2] Implement `create`, `update`, and `delete` in `backend/app/services/task_service.py`, calling `resolve_actor` first, with the check order in plan.md "Services" and the enforcement table in data-model.md
- [X] T081 [US2] Implement `POST /meetings/{meetingId}/tasks`, `PATCH /tasks/{taskId}`, and `DELETE /tasks/{taskId}` in `backend/app/api/routers/tasks.py`, with wiring in `backend/app/api/dependencies.py`, `backend/app/api/mappers.py`, and `backend/app/main.py`
- [X] T082 [US2] With the backend running, run `npm run gen:api` to update `frontend/src/api/schema.d.ts`
- [X] T083 [US2] Implement `create`, `update`, and `remove` in `frontend/src/api/tasksApi.ts`
- [X] T084 [US2] Implement `useTaskMutations` in `frontend/src/features/tasks/useTaskMutations.ts`, refreshing meeting data, announcing success with `Notice`, and handling errors per contracts/ui-contract.md "Error handling"
- [X] T085 [P] [US2] Create `ConfirmDialog` in `frontend/src/components/ConfirmDialog.tsx`
- [X] T086 [US2] Create `TaskForm` for add and edit in `frontend/src/features/tasks/TaskForm.tsx`, with the assignee initially unselected
- [X] T087 [US2] Add creator controls (add, edit, delete with confirmation) to `frontend/src/features/tasks/TaskList.tsx` and `frontend/src/features/tasks/TaskRow.tsx`, shown only when `canManageTasks` is true
- [X] T088 [US2] Run the "Automated checks" in quickstart.md, fix failures in `backend/` and `frontend/`, confirm the Independent Test above, verify the task controls and dialogs at 360px and 1280px (no sideways scrolling, touch and keyboard), and update setup and API documentation in `README.md`

**Checkpoint**: Meetings carry assigned action items

---

## Phase 5: User Story 3 - Assignee tracks work in My Tasks (Priority: P3)

**Goal**: Each person sees only their tasks in three columns and changes status by drag or select

**Independent Test**: With tasks assigned to several people, enter "Rahul": only Rahul's tasks are
listed; move one by both methods; the creator sees the new status in the meeting.

### Tests for User Story 3

- [X] T089 [P] [US3] API tests in `backend/tests/api/test_task_status.py`: BR-10 and BR-12, every transition, same status accepted, creator rejected, former assignee rejected after reassignment, 404, and no change after rejection
- [X] T090 [P] [US3] API tests for BR-13 in `backend/tests/api/test_my_tasks.py`: all own tasks across meetings, none of others, ordering, matching by name rule, unknown name returns empty, and reads create no person; failure cases: a missing, blank, too long, or badly encoded name header returns 422 (`NAME_REQUIRED` or `INVALID_NAME`) in the standard error shape
- [X] T091 [P] [US3] Test with two competing sessions that a reassignment and the former assignee's status change cannot interleave, in `backend/tests/database/test_concurrency.py`
- [X] T092 [P] [US3] End-to-end API test of the main walkthrough (constitution XII) in `backend/tests/workflow/test_walkthrough.py`
- [X] T093 [P] [US3] Contract tests for set status and My Tasks in `backend/tests/architecture/test_openapi_status.py`
- [X] T094 [P] [US3] Test drop outcomes, including outside a column and the same column, in `frontend/src/features/my-tasks/resolveDrop.test.ts`
- [X] T095 [P] [US3] Tests for three columns with empty messages, filtering as returned, select status change, optimistic move, rollback with message, disabled while saving, and opening a meeting in `frontend/src/features/my-tasks/MyTasksPage.test.tsx`
- [X] T096 [P] [US3] Tests for status control versus read-only label in meeting details, and 403 reload, in `frontend/src/features/tasks/StatusControl.test.tsx`

### Implementation for User Story 3

- [X] T097 [US3] Add list-for-assignee to `backend/app/repositories/task_repository.py` per data-model.md "Main queries"
- [X] T098 [US3] Add `TaskStatusUpdate`, `MyTask`, and `MyTaskList` to `backend/app/schemas/task.py` (data-model.md `Task.status`)
- [X] T099 [US3] Add `change_status` and `list_for` to `backend/app/services/task_service.py`, calling `resolve_actor` first, checking the assignee inside the write transaction, and validating the status value in the service (BR-01, BR-10)
- [X] T100 [US3] Add `PUT /tasks/{taskId}/status` and `GET /my-tasks` to `backend/app/api/routers/tasks.py` and mappings to `backend/app/api/mappers.py`
- [X] T101 [US3] With the backend running, run `npm run gen:api` to update `frontend/src/api/schema.d.ts`
- [X] T102 [US3] Add `setStatus` and `listMine` to `frontend/src/api/tasksApi.ts`
- [X] T103 [US3] Implement the optimistic `useChangeTaskStatus` in `frontend/src/features/tasks/useChangeTaskStatus.ts` per plan.md "My Tasks board", updating both meeting and My Tasks data and announcing success with `Notice`
- [X] T104 [US3] Create the native-select `StatusControl` with text labels and status colors in `frontend/src/features/tasks/StatusControl.tsx`
- [X] T105 [US3] Show `StatusControl` in `frontend/src/features/tasks/TaskRow.tsx` when `canChangeStatus` is true, otherwise a status label
- [X] T106 [P] [US3] Implement the pure `resolveDrop` function in `frontend/src/features/my-tasks/resolveDrop.ts`
- [X] T107 [US3] Create `TaskCard` (drag handle, meeting title and link, `StatusControl`) and `StatusColumn` (drop target, empty message) in `frontend/src/features/my-tasks/`
- [X] T108 [US3] Create `KanbanBoard` with pointer, touch (press delay), and keyboard sensors in `frontend/src/features/my-tasks/KanbanBoard.tsx`
- [X] T109 [US3] Implement `useMyTasks` and `MyTasksPage` in `frontend/src/features/my-tasks/`, with columns stacked at 720px and narrower, and replace the temporary page in `frontend/src/app/routes.tsx`
- [X] T110 [US3] Run the "Automated checks" in quickstart.md, fix failures in `backend/` and `frontend/`, confirm the Independent Test above including a real drag, verify the changed screens at 360px and 1280px (no sideways scrolling, touch and keyboard), and update setup and API documentation in `README.md`

**Checkpoint**: The full flow from meeting to completed task works

---

## Phase 6: User Story 4 - Revisit previous meetings (Priority: P4)

**Goal**: List past meetings the current person attends or created, with task counts

**Independent Test**: With meetings dated before, on, and after today, some including the current
person and some not, the list shows exactly the qualifying past ones, newest first, and opens them.

### Tests for User Story 4

- [X] T111 [P] [US4] API tests in `backend/tests/api/test_previous_meetings.py`: BR-06, attended or created only, today and future excluded, ordering, task counts, empty result, and invalid or missing `before`
- [X] T112 [P] [US4] Contract test for previous meetings in `backend/tests/architecture/test_openapi_previous.py`
- [X] T113 [P] [US4] Tests for the list, local today sent as `before`, empty state, error with Retry, and opening a meeting in `frontend/src/features/meetings/PreviousMeetingsPage.test.tsx`

### Implementation for User Story 4

- [X] T114 [US4] Add list-previous to `backend/app/repositories/meeting_repository.py` per data-model.md "Main queries"
- [X] T115 [US4] Add `list_previous` to `backend/app/services/meeting_service.py`
- [X] T116 [US4] Add `GET /previous-meetings` to `backend/app/api/routers/meetings.py`
- [X] T117 [US4] With the backend running, run `npm run gen:api` to update `frontend/src/api/schema.d.ts`
- [X] T118 [US4] Add `listPrevious` to `frontend/src/api/meetingsApi.ts`
- [X] T119 [US4] Implement `usePreviousMeetings`, `MeetingListItem`, and `PreviousMeetingsPage` in `frontend/src/features/meetings/`, usable from 360px, and replace the temporary page in `frontend/src/app/routes.tsx`
- [X] T120 [US4] Run the "Automated checks" in quickstart.md, fix failures in `backend/` and `frontend/`, confirm the Independent Test above, verify the changed screens at 360px and 1280px (no sideways scrolling, touch and keyboard), and update setup and API documentation in `README.md`

**Checkpoint**: All data screens are complete

---

## Phase 7: User Story 5 - Use MAT on a phone or a desktop (Priority: P5)

**Goal**: A final cross-screen pass: every screen, built responsive in its own story, works together
from 360px to desktop width, by touch and keyboard, matching the visual design

**Independent Test**: Complete the walkthrough at 360px using touch only, then on desktop, with no
sideways scrolling.

### Tests for User Story 5

- [X] T121 [P] [US5] Cross-screen tests for bottom navigation on narrow screens (only the three destinations, active one marked, on every route) in `frontend/src/components/BottomNav.test.tsx`
- [X] T122 [P] [US5] Tests that selecting a date on a narrow screen opens the day list with every meeting and Create, in `frontend/src/features/calendar/CalendarNarrow.test.tsx`

### Implementation for User Story 5

- [X] T123 [P] [US5] Test that the hook in `frontend/src/lib/useMediaQuery.ts` follows width changes across 720px, in `frontend/src/lib/useMediaQuery.test.ts`
- [X] T124 [US5] Review navigation on every screen, keeping content clear of the fixed bar, and refine `frontend/src/components/AppShell.tsx` and `frontend/src/components/BottomNav.tsx`
- [X] T125 [US5] Review the narrow calendar with crowded dates and refine `frontend/src/features/calendar/`
- [X] T126 [P] [US5] Review the stacked board with many and long tasks and refine the style modules of `frontend/src/features/my-tasks/`
- [X] T127 [P] [US5] Review every dialog as a narrow-screen sheet, including long content, and refine the styles for `frontend/src/components/Dialog.tsx`
- [X] T128 [P] [US5] Review long titles and names on meeting details, task forms, and previous meetings, and refine the style modules of `frontend/src/features/meetings/` and `frontend/src/features/tasks/`
- [X] T129 [P] [US5] Review name entry against FR-034 and refine the style modules of `frontend/src/features/identity/`
- [X] T130 [US5] Apply 44px touch targets, visible keyboard focus, and the FR-034 appearance (cards, accent, initials, status colors) across `frontend/src/styles/global.css` and `frontend/src/components/`
- [X] T131 [US5] Run the "Automated checks" in quickstart.md, fix failures in `frontend/`, and check each screen at 360px and 1280px against FR-034 and contracts/ui-contract.md

**Checkpoint**: All five user stories are complete

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Whole-system verification and documentation

- [X] T132 [P] Test that the generated OpenAPI has exactly the operations in contracts/openapi.yaml, with no extras, in `backend/tests/architecture/test_openapi_complete.py`
- [X] T133 [P] Create `backend/scripts/seed_volume.py` accepting `--meetings` and `--tasks`, writing through the application services to the configured database
- [X] T134 [P] Create `backend/scripts/load_check.py` accepting `--people`, running concurrent reads and writes against a running backend and reporting the 95th percentile and errors
- [X] T135 [P] Finalize setup, run, test, and API documentation, including the notice that names are not secure authentication, in `README.md`
- [X] T136 Check business rule coverage against data-model.md "Where each rule is enforced", adding any missing allowed or rejected case under `backend/tests/`
- [X] T137 Run quickstart.md "Automated checks" and scenarios 1 to 5 from a clean database, fixing failures in `backend/` and `frontend/`
- [X] T138 Run quickstart.md scenario 8 using `backend/data/volume.db` and record the results in `specs/001-meeting-action-tracker/quickstart.md`
- [ ] T139 Run quickstart.md scenarios 6 and 7 (second device, touch drag, 360px and 1280px, keyboard); needs a person with a phone; record results in `specs/001-meeting-action-tracker/quickstart.md`
- [ ] T140 Run quickstart.md scenario 9 with first-time people (SC-001, SC-002, SC-009); needs human participants; record results in `specs/001-meeting-action-tracker/quickstart.md`

---

## Dependencies & Execution Order

### Phase dependencies

```mermaid
flowchart LR
    S[Setup] --> F[Foundational] --> US1
    US1 --> US2 --> US3
    US1 --> US4
    US3 --> US5
    US4 --> US5
    US5 --> P[Polish]
```

- **US1** needs only Foundational.
- **US2** needs US1 (meetings and the details screen).
- **US3** needs US2 (shared task repository, service, router, and tasks to track).
- **US4** needs only US1. It can run alongside US2 and US3, but both US3 and US4 edit
  `frontend/src/app/routes.tsx` and regenerate `schema.d.ts`, so do those steps one at a time.
- **US5** adapts the screens from US1 to US4.

### Order inside Setup and Foundational

- T002 before T003. T004 before T005, T006, and T007.
- Backend: T009, T010, T011 in order. T012 before T013 and T014. T016 before T017 to T020.
  Models and T010 before T021, then T022. T023 and T012 before T024. T011 and T013 before T025.
  T024 and T025 before T026. T022 and T026 before T027. T027 before T029 and T030.
- Frontend: T034 before T035. T035 before T041. T041 before T042. T042 before T043 and T044.
  T037 before T043.

### Within each user story

1. Write the tests and see them fail.
2. Repositories, then services, then schemas and routers.
3. Regenerate API types, then API service, hooks, and components.
4. Finish with the story's check task before starting a dependent story.

Backend API tests that need data from a later endpoint should create it through repositories in
test fixtures.

---

## Parallel Execution Examples

| Story | Can run together |
|-------|------------------|
| US1 tests | T045 to T052 |
| US1 build | T053, T054, T055, T058, T059; later T065, T066, T072 |
| US2 | T075, T076, T077; T085 alongside backend work |
| US3 | T089 to T096; T106 alongside backend work |
| US4 | T111, T112, T113 |
| US5 | T121, T122; T126 to T129 |
| Polish | T132 to T135 |

---

## Implementation Strategy

### MVP first

1. Complete Setup and Foundational.
2. Complete User Story 1.
3. Stop and validate with two sessions, then demonstrate.

User Story 1 is the smallest demonstrable increment. The first release that fulfils the product's
purpose of tracking actions is User Stories 1 to 3.

### Incremental delivery

1. US1: shared calendar and meetings
2. US2: assigned tasks
3. US3: status tracking
4. US4: previous meetings
5. US5: phone and desktop finish
6. Polish: volume, documentation, and manual validation

Each story delivers its screens at both phone and desktop widths, verifies them, and updates the
documentation (constitution, definition of done). US5 is the final cross-screen pass.

### Two developers

After the User Story 1 API is in place, one can take backend tasks and one frontend tasks within
each story, or one takes US2 and US3 while the other takes US4.

---

## Notes

- T074, T088, T110, T120, T131, and T137 include checks in a real browser. If the implementer cannot
  operate a browser, report those checks as not done and ask a person to do them before marking the
  task complete.
- Never skip or weaken a test to finish a task (constitution, "Quality Standards").
- Record any package version change in research.md section 1.

---

## Phase 9: Convergence

- [X] T141 CRITICAL Add regression tests for earlier fixes: only the latest notice is shown (`frontend/src/components/Notice.test.tsx`) and the load check drops idle connections before the server does (`backend/tests/unit/test_load_check.py`) per Constitution XII (partial)
- [X] T142 Define "50 people active at once" in `specs/001-meeting-action-tracker/spec.md` (one request per person every 5 seconds on average, four reads to one write, for 5 minutes) and update the matching note in `specs/001-meeting-action-tracker/quickstart.md` per SC-007 (partial)
- [X] T143 Record in `specs/001-meeting-action-tracker/spec.md` that a typed attendee name not yet added is included when the meeting is created per FR-013 (unrequested)
- [ ] T144 Run the walkthrough in WebKit and Firefox engines at 360px and 1280px against a separate database and record results in `specs/001-meeting-action-tracker/quickstart.md` per SC-008 (partial)
- [X] T145 Replace unmeasurable appearance wording in `specs/001-meeting-action-tracker/spec.md` with measurable values and test them in `frontend/src/styles/tokens.test.ts` per FR-034 (partial)
- [X] T146 Type-check backend tests and migrations in `backend/pyproject.toml` and update the commands in `README.md`, `specs/001-meeting-action-tracker/quickstart.md`, and `specs/001-meeting-action-tracker/plan.md` per Constitution X (partial)
- [X] T147 Remove the temporary Sync Impact Report comment from `.specify/memory/constitution.md` per Constitution "Governance" (partial)

---

## Phase 10: In-memory storage and Vercel deployment

- [X] T148 Replace the SQLite store with `backend/app/core/store.py`, dataclass entities, repositories, and a locking unit of work with `read()` and `write()`; remove SQLAlchemy, Alembic, and `backend/migrations/` per constitution IV and data-model.md
- [X] T149 Remove the 409 and 503 responses and handlers, and regenerate `frontend/src/api/schema.d.ts`, per contracts/openapi.yaml
- [X] T150 Allow configured frontend origins (`MAT_CORS_ORIGINS`) in `backend/app/main.py`, with tests, per research.md section 17
- [X] T151 Move backend tests to the in-memory store, adding rollback, ID, restart, and competing-write tests in `backend/tests/store/`
- [X] T152 Seed volume data through the API in `backend/scripts/seed_volume.py` per quickstart.md scenario 8
- [X] T153 Add `frontend/vercel.json` and update `README.md` for in-memory data and Vercel and Render deployment per plan.md "Deployment"
- [X] T154 Run all automated checks and the volume check on the new store
- [X] T155 Keep the frontend on Render: update plan.md, research.md, and `README.md`, and remove `frontend/vercel.json` per plan.md "Deployment"
