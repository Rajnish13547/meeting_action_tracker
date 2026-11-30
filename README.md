# Meeting Action Tracker

A full-stack web app that keeps meeting action items from getting lost. A team shares one calendar,
records who attended each meeting, assigns tasks to attendees, and follows each task from **To Do**
to **Completed**.

**Stack:** React and TypeScript frontend, Python (FastAPI) REST API, deployed on Render.

## Live demo

- **App:** <https://meeting-action-tracker-9p86.onrender.com>
- **API documentation:** <https://meeting-action-tracker-api.onrender.com/docs>

The demo runs on Render's free tier, so the first request can take about a minute while the server
wakes up. Data is held in memory and resets whenever the server restarts or goes to sleep.

**Try it:** enter any name, create a meeting with a second attendee, and add a task for them. Then
open the app in another browser under the second name and move the task on **My Tasks**.

## Screenshots

**Shared calendar:** everyone sees the same meetings.

![Monthly calendar showing a meeting on 10 September](docs/screenshots/calendar.png)

**Meeting details:** the creator manages tasks and sees their progress.

![Meeting page with three attendees and three assigned tasks](docs/screenshots/meeting-details.png)

**My Tasks:** each person's tasks on a drag-and-drop board.

![Task board with To Do, In Progress and Completed columns](docs/screenshots/my-tasks.png)

**On a phone:**

<img src="docs/screenshots/my-tasks-mobile.png" alt="Task board on a narrow screen with bottom navigation" width="300">

## Features

- **No sign-up:** enter a name to start. Capital letters and extra spaces are ignored when matching
  names.
- **Shared calendar:** browse by month, create meetings, and open them from any device.
- **Task management:** a meeting's creator can add, edit, reassign, and delete its tasks. Each task
  belongs to one attendee.
- **My Tasks:** change status by dragging a card or using a menu. Only the assignee can do this.
- **Previous Meetings:** revisit past meetings you created or attended.
- **Responsive:** works on desktop and mobile.

## Tech stack

| Layer | Tools |
|-------|-------|
| Frontend | React 19, TypeScript, Vite, React Router, TanStack Query, dnd-kit, CSS Modules |
| Backend | Python 3.12, FastAPI, Pydantic, Uvicorn |
| Storage | Thread-safe in-memory store (no database) |
| Testing and quality | pytest, Vitest, Testing Library, MSW, mypy (strict), Ruff, ESLint, Prettier |
| Hosting | Render (web service and static site) |

## Engineering highlights

```text
frontend/src/  features (screens) → api (the only HTTP code)
                                     │ REST / JSON
backend/app/   api (routers) → services (rules) → repositories → in-memory store
```

- **Layered backend:** business rules and permissions are enforced on the server, and an
  architecture test fails if a layer imports something it should not.
- **Safe concurrent writes:** the store is locked during each operation, and a failed write is rolled
  back completely.
- **Responsive status changes:** the screen updates immediately and reverts if saving fails.
- **Typed API client:** TypeScript types are generated from the backend's OpenAPI description.
- **Tested:** 256 backend and 113 frontend tests. A five-minute local load test with 50 simulated
  users, 500 meetings, and 2,000 tasks had no errors and a 95th percentile response time of about
  11 ms.

## How it was built

Built with spec-driven development using [GitHub Spec Kit](https://github.com/github/spec-kit), with
**Claude Code** (Anthropic) as the AI coding agent. Each stage is recorded in the repository:

| Stage | Document |
|-------|----------|
| Principles | [Constitution](.specify/memory/constitution.md) |
| Requirements | [Specification](specs/001-meeting-action-tracker/spec.md) |
| Design | [Technical plan](specs/001-meeting-action-tracker/plan.md), [data model](specs/001-meeting-action-tracker/data-model.md), [API contract](specs/001-meeting-action-tracker/contracts/openapi.yaml) |
| Work breakdown | [Tasks](specs/001-meeting-action-tracker/tasks.md) |
| Starting material | [Requirements document and mockup](docs/) |

## Scope and limitations

This is a deliberately small first version (MVP).

- **Names are not authentication.** Anyone can type any name, so the creator and assignee
  restrictions rely on trust. Do not use it for sensitive data.
- Data is lost when the backend restarts.
- Meetings cannot be edited or deleted, and attendees are fixed once a meeting is created.
- Other people's changes appear when you open or reload a screen.

## Run locally

You need Node.js 24 (24.14.1 or later) and [uv](https://docs.astral.sh/uv/) with Python 3.12.

Backend:

```bash
cd backend
uv sync
cp .env.example .env
uv run uvicorn app.main:app --port 8000
```

Frontend, in a second terminal:

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
```

Open <http://localhost:5173>. API documentation is at <http://127.0.0.1:8000/docs>.

### Checks

```bash
# in backend/
uv run pytest
uv run ruff check . && uv run ruff format --check .
uv run mypy

# in frontend/
npm run test
npm run lint && npm run format:check && npm run typecheck && npm run build
npm run gen:api:check   # backend must be running
```

More validation steps, including the load test, are in the
[quickstart guide](specs/001-meeting-action-tracker/quickstart.md).

## API

| Method and path | Purpose |
|-----------------|---------|
| `POST /api/people` | Record an entered name and return its saved spelling |
| `GET /api/meetings?from&to` | Meetings in a date range, for the calendar |
| `POST /api/meetings` | Create a meeting |
| `GET /api/meetings/{meetingId}` | Meeting details with attendees and tasks |
| `GET /api/previous-meetings?before` | Past meetings the current person attends or created |
| `POST /api/meetings/{meetingId}/tasks` | Add a task (creator only) |
| `PATCH /api/tasks/{taskId}` | Change a task's title or assignee (creator only) |
| `DELETE /api/tasks/{taskId}` | Delete a task (creator only) |
| `PUT /api/tasks/{taskId}/status` | Set a task's status (assignee only) |
| `GET /api/my-tasks` | Tasks assigned to the current name |

Every request except `POST /api/people` sends the current name in the `X-Person-Name` header,
percent-encoded. Errors have the shape `{"error": {"code", "message", "details"}}`.

## Deployment

Both parts run on Render.

| Setting | Backend (Python web service) | Frontend (static site) |
|---------|------------------------------|------------------------|
| Root directory | `backend` | `frontend` |
| Build command | `uv sync --frozen --no-dev` | `npm ci && npm run build` |
| Start command | `uv run --no-dev uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1` | not needed |
| Publish directory | not needed | `dist` |
| Environment | `PYTHON_VERSION=3.12.11` | `NODE_VERSION=24.14.1` |

Keep one backend worker, because each process would hold its own data. Add these rewrite rules to the
static site, in this order:

| Source | Destination |
|--------|-------------|
| `/api/*` | `https://<backend>.onrender.com/api/*` |
| `/*` | `/index.html` |

To host the frontend elsewhere, set `VITE_API_BASE_URL` to the backend's `/api` address when
building, and add the frontend's address to the backend's `MAT_CORS_ORIGINS` (comma-separated).
