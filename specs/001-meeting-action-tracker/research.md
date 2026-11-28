# Research: Meeting Action Tracker (MVP)

**Date**: 2026-11-28 | **Plan**: [plan.md](plan.md)

All Technical Context unknowns are resolved below. No `NEEDS CLARIFICATION` items remain.

## 0. Technology stack

- **Decision**: React with TypeScript, FastAPI, SQLite, REST with JSON.
- **Rationale**: Required by the constitution.

## 1. Versions and compatibility

Latest versions were read from the npm registry and PyPI on 2026-11-28. Compatibility was judged
from published package metadata; nothing has been installed or run yet.

| Package | Version | Package | Version |
|---------|---------|---------|---------|
| Python | 3.12 | Node.js | 24.14.1 |
| fastapi | 0.165.0 | react, react-dom | 19.3.1 |
| pydantic | 2.14.4 | react-router | 8.5.3 |
| pydantic-settings | 2.16.3 | @tanstack/react-query | 5.108.4 |
| sqlalchemy | 2.1.9 | @dnd-kit/core | 6.3.1 |
| alembic | 1.20.1 | vite | 8.4.0 |
| uvicorn | 0.54.0 | @vitejs/plugin-react | 6.3.0 |
| pytest | 9.2.0 | typescript | **5.9.3** |
| httpx2 | 2.16.2 | vitest | 5.1.2 |
| ruff | 0.17.6 | jsdom | **29.1.1** |
| mypy | 2.4.1 | msw | 3.0.8 |
| pyyaml | latest 6.x | @testing-library/react | 16.3.3 |
| | | @testing-library/dom | 10.4.2 |
| | | @testing-library/user-event | 14.6.13 |
| | | @testing-library/jest-dom | 8.0.0 |
| | | eslint | 10.x |
| | | typescript-eslint | 8.74.0 |
| | | eslint-plugin-react-hooks | 7.1.1 |
| | | prettier | 3.10.1 |
| | | openapi-typescript | 7.13.0 |

Deliberately not the newest:

- **Python 3.12, managed by uv**: FastAPI 0.165.0 requires 3.11 or later. The machine's default
  `python3` is 3.9.6; uv already has 3.12 installed.
- **TypeScript 5.9.3, not 7.x**: `openapi-typescript` accepts only 5.x, and `typescript-eslint`
  accepts versions below 6.1.
- **jsdom 29.1.1, not 30 or later**: jsdom 30 requires Node 24.15 or later; the installed Node is
  24.14.1.
- **httpx2 for the test client**: current Starlette and FastAPI list it for their test client.

**Implementation record (2026-11-28)**: All versions above installed with no peer conflicts and are
locked in `backend/uv.lock` and `frontend/package-lock.json`. Versions not listed above or listed as
ranges were fixed as follows.

| Package | Version | Package | Version |
|---------|---------|---------|---------|
| pyyaml | 6.0.4 | types-pyyaml | 6.0.12.20261122 |
| eslint | 10.16.0 | @eslint/js | 10.0.1 |
| eslint-plugin-react-refresh | 0.5.8 | globals | 17.14.0 |
| @dnd-kit/utilities | 3.2.2 | @types/node | 24.19.4 |
| @types/react | 19.3.3 | @types/react-dom | 19.3.0 |

API differences found: MSW 3 names the unmatched-request option `onUnhandledFrame`; SQLAlchemy 2.1
types a query as `Select[A, B]`, not `Select[tuple[A, B]]`; jsdom 29 has neither `matchMedia` nor
modal dialog methods, so tests provide both.

## 2. Dependency management

- **Decision**: uv with `pyproject.toml` and `uv.lock`; npm with `package-lock.json`.
- **Rationale**: Meets the constitution's pinned-or-locked rule; both tools are installed.
- **Alternatives**: pip with requirements files (weaker locking), Poetry (extra install).

## 3. Backend execution model

- **Decision**: Synchronous path operations and synchronous SQLAlchemy, one Uvicorn process.
- **Rationale**: SQLite writes are serialized anyway; synchronous code is simpler to read and test,
  and is ample for 50 concurrent people.
- **Alternatives**: Async SQLAlchemy with aiosqlite (more complexity, no benefit at this scale).

## 4. SQLite configuration and concurrency

- **Decision**:
  - On every connection: `foreign_keys=ON`, `journal_mode=WAL`, `busy_timeout=5000`.
  - Take over transaction control (driver `isolation_level=None`, explicit `BEGIN` from a SQLAlchemy
    event). Write use cases start with `BEGIN IMMEDIATE`; reads use a deferred `BEGIN`.
  - Primary keys use `AUTOINCREMENT`.
- **Rationale**: Permission checks read before they write. Without an immediate lock, a creator
  could reassign a task between the assignee check and the status update, letting a former
  assignee's change through. `AUTOINCREMENT` stops a deleted task's ID being reused, so a stale
  screen can never act on a different, newer task.
- **Alternatives**: Version columns with optimistic locking (more API surface), conditional updates
  (puts business rules in repositories), PostgreSQL (needs a server; the constitution says SQLite).
- **Verify**: A test with two competing sessions must show the former assignee is rejected.

## 5. Transaction boundary

- **Decision**: Services own it through a small unit-of-work object; repositories never commit.
  Services commit before returning.
- **Rationale**: Success is reported only after data is persisted. Committing in the teardown of a
  request dependency can happen after the response is sent.
- **Alternatives**: Commit inside repositories (no atomic multi-step writes).

## 6. Schema migrations

- **Decision**: Alembic with a constraint naming convention and batch mode enabled for SQLite. The
  migration environment uses the application's engine factory.
- **Rationale**: Required by the constitution; named constraints keep later migrations possible.
- **Note**: A later migration that rebuilds a referenced table needs foreign keys switched off for
  that migration only, followed by `PRAGMA foreign_key_check`.

## 7. Carrying the current person's name

- **Decision**: Header `X-Person-Name`, value percent-encoded UTF-8 (`encodeURIComponent`). The
  backend decodes strictly and normalizes. Required on every endpoint except `POST /api/people`.
- **Rationale**: Header values cannot safely carry non-Latin characters unencoded. A header works
  the same for reads, writes, and deletes. This is identification only, not security.
- **Alternatives**: Query or body field (inconsistent across methods), cookie or token (implies a
  session or authentication, which is excluded), person ID header (the constitution requires the
  name).

## 8. Name matching (FR-005)

- **Decision**: Display name = trim, then collapse runs of whitespace to one space. Match key =
  Unicode NFC, then `casefold()`, then NFC. Store both; the key is unique. Control characters are
  rejected. Length 1 to 50 characters is measured on the display name.
- **Rationale**: SQLite's case-insensitive collation handles ASCII only. `casefold` handles other
  alphabets; NFC treats identical accented characters typed differently as the same.
- **Consequence**: Caseless matching also equates a few pairs such as "Straß" and "Strass".
- **Alternatives**: `COLLATE NOCASE` (ASCII only), lower-casing (weaker for non-English names).

## 9. Permissions in responses

- **Decision**: Responses include `canManageTasks` and per-task `canChangeStatus`, computed by the
  backend for the current name.
- **Rationale**: The frontend never re-implements name matching or rules to show or hide controls.
  The backend still checks every write.
- **Alternatives**: Compare names in the browser (duplicated logic that can drift).

## 10. API style and errors

- **Decision**: Resources under `/api`; camelCase JSON; request models reject unknown fields; one
  error shape for every failure, including framework validation, unknown route, and wrong method.
  `status` is a single-value sub-resource of a task because it has its own permission rule.
- **Status codes**: 422 invalid input, 403 not allowed, 404 missing, 409 integrity conflict, 503
  storage busy or unavailable, 500 unexpected.
- **Detail**: Override FastAPI's default 422 handler and declare the error model on routes so the
  OpenAPI document stays accurate. Parse dates strictly as `YYYY-MM-DD`; Pydantic's default date
  parsing also accepts timestamps. Bound integer IDs to the SQLite range.
- **Alternatives**: URL versioning (no second client or version exists yet).

## 11. Frontend tooling and state

- **Decision**: Vite; React Router from the `react-router` package in its component (declarative)
  mode; TanStack Query for server data; React context for the current name; local component state
  for the rest.
- **Rationale**: TanStack Query provides loading and error states, refetch on opening a screen
  (FR-029), and optimistic updates with rollback. No global store is needed.
- **Required settings**: `networkMode: 'always'` so that requests made offline fail at once instead
  of being queued and replayed; no automatic retry for 4xx responses or for any write.
- **Alternatives**: Redux Toolkit (more code), hand-written fetching hooks (re-implements caching
  and rollback).

## 12. Session handling

- **Decision**: Store only the current name in `sessionStorage`. Switching names removes it and
  clears all cached server data.
- **Rationale**: Survives reload and ends with the browser tab (FR-003); permitted by principle V.
- **Consequence**: Each new tab asks for a name, which also allows two people to be tried side by
  side.
- **Alternatives**: `localStorage` (outlives the session), memory only (lost on reload).

## 13. Drag and drop

- **Decision**: `@dnd-kit/core` with pointer, touch (press delay), and keyboard sensors, using a
  drag handle. A native select on each card and task row is the direct status control.
- **Rationale**: Native HTML drag and drop is unreliable on touch screens. The select works by tap
  and keyboard without dragging.
- **Alternatives**: Native HTML drag events; `@dnd-kit/react` (still before version 1.0).

## 14. Calendar

- **Decision**: A small custom month grid with date utilities that treat dates as `YYYY-MM-DD`
  strings and never convert through UTC.
- **Rationale**: Only one month view is needed. `new Date('2026-09-10')` is read as UTC and can
  show the wrong day.
- **Alternatives**: A calendar library (large, and hard to match to the visual design).

## 15. Styling

- **Decision**: CSS Modules with shared custom properties for the visual design; one breakpoint at
  720px; no UI framework.
- **Alternatives**: Tailwind or a component library (extra dependency with no current need).

## 16. Typed API contract

- **Decision**: Generate `src/api/schema.d.ts` from the running backend's OpenAPI document with
  `openapi-typescript`, and commit the result. A backend test compares the generated document with
  [contracts/openapi.yaml](contracts/openapi.yaml).
- **Rationale**: Contract drift becomes a type error or test failure, without shared source code.

## 17. Local networking

- **Decision**: The Vite dev and preview servers forward `/api` to the backend, so the browser uses
  one origin and CORS stays disabled. For a second device, expose only the frontend server on the
  local network.
- **Rationale**: The backend stays bound to the local machine; no hard-coded addresses.
- **Warning**: Anyone on that network can use the app under any name. Use trusted networks only.

## 18. Testing

- **Decision**: pytest with a temporary SQLite file built by the real migrations; Vitest, React
  Testing Library, and MSW for the frontend. Responsive behaviour is checked by hand at 360px and
  1280px.
- **Rationale**: Testing against migrations catches schema drift. MSW exercises the real API service
  layer.
- **Note**: jsdom has no layout, so drag outcomes are tested through the drop handler function and
  real dragging is checked by hand. Provide test stubs for `matchMedia` and, if jsdom lacks them,
  dialog methods.
- **Alternatives**: Browser end-to-end tests with Playwright (not in the constitution's stack; can
  be proposed later).

## Accepted limitations

- If a create request succeeds but its response is lost, a manual retry can create a duplicate.
  Repeated button presses are prevented by disabling the button while saving.
- Other sessions see changes on the next load, window focus, or navigation, not live.
