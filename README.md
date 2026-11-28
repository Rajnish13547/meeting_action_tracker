# Meeting Action Tracker

A shared workspace for meetings and action items. People identify themselves by name, create
meetings on a common calendar, assign tasks to attendees, and track task status.

> **Names are not secure authentication.** Anyone can type any name, and the creator and assignee
> restrictions rely on that trust. Use MAT only with a trusted group and no sensitive data.

## Live demo

- Application: <https://meeting-action-tracker-9p86.onrender.com>
- Backend API: <https://meeting-action-tracker-api.onrender.com> ([documentation](https://meeting-action-tracker-api.onrender.com/docs))

**Data is held in the backend's memory and is lost when the server restarts.** Render's free tier
sleeps when idle, so the first request can be slow (about a minute) and the data will have been
reset.

## How it was built

Spec-driven development with [GitHub Spec Kit](https://github.com/github/spec-kit), using
**Claude Code** (Anthropic) as the AI coding agent: constitution, specification, plan, tasks, then
implementation.

## What you can do

- Enter a name. Names that differ only in capital letters or spacing are the same person.
- Browse the shared calendar, create meetings, and open any meeting from any device.
- If you created a meeting, add, edit, reassign, and delete its tasks. A task is assigned to one
  attendee and starts as To Do. Everyone else can read the tasks.
- Open My Tasks to see the tasks assigned to you. Move a task between To Do, In Progress, and
  Completed by dragging its handle or choosing a status. Only the assigned person can do this, there
  or on the meeting page.
- Open Previous Meetings to revisit meetings dated before today that you attended or created.

Attendees cannot be changed after a meeting is created, and meetings cannot be edited or deleted.
Other people's changes appear when you open or reload a screen.

## Requirements

- Node.js 24.14.1 or a later 24.x release, with npm
- [uv](https://docs.astral.sh/uv/) with Python 3.12 (`uv python install 3.12`)

## Set up and run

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

Open <http://localhost:5173>.

There is no database: data stays in the backend's memory until the backend stops.

### If a port is already in use

Start the backend with another `--port` and set `MAT_PROXY_TARGET` in `frontend/.env` to match. For
the frontend, run `npm run dev -- --port <port>`.

### Configuration

| Variable | Where | Default | Purpose |
|----------|-------|---------|---------|
| `MAT_CORS_ORIGINS` | `backend/.env` | empty | Frontend addresses allowed to call the API directly, comma-separated |
| `MAT_PROXY_TARGET` | `frontend/.env` | `http://127.0.0.1:8000` | Where the frontend server forwards `/api` |
| `VITE_API_BASE_URL` | `frontend/.env` | `/api` | Address the browser uses for the API |

## Deployment

Both parts run on Render.

**Backend** (Web Service, Python):

| Setting | Value |
|---------|-------|
| Root directory | `backend` |
| Build command | `uv sync --frozen --no-dev` |
| Start command | `uv run --no-dev uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1` |
| `PYTHON_VERSION` | `3.12.11` |

Keep one worker: each process would hold its own data.

**Frontend** (Static Site):

| Setting | Value |
|---------|-------|
| Root directory | `frontend` |
| Build command | `npm ci && npm run build` |
| Publish directory | `dist` |
| `NODE_VERSION` | `24.14.1` |

Add these rewrite rules, in this order:

| Source | Destination |
|--------|-------------|
| `/api/*` | `https://<backend>.onrender.com/api/*` |
| `/*` | `/index.html` |

To host the frontend elsewhere instead, set `VITE_API_BASE_URL` to the backend's `/api` address when
building, and list the frontend's address in the backend's `MAT_CORS_ORIGINS`.

### Using a second device

Run `npm run dev -- --host` and open the network address it prints on the other device. The backend
stays reachable only through the frontend server. **Anyone on that network can then use MAT under any
name**, so do this only on a network you trust, and restart without `--host` afterwards.

## API

Interactive documentation is at <http://127.0.0.1:8000/docs> while the backend runs. The agreed
contract is in
[specs/001-meeting-action-tracker/contracts/openapi.yaml](specs/001-meeting-action-tracker/contracts/openapi.yaml).

Every request except `POST /api/people` carries the current name in the `X-Person-Name` header,
percent-encoded.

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

Every error has the shape `{"error": {"code", "message", "details"}}`.

## Development

```text
backend/app/   api (controllers) → services (rules) → repositories → in-memory store
frontend/src/  features (screens) → api (the only HTTP code) → backend
```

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

After changing the API, run `npm run gen:api` in `frontend/` with the backend running.

### Volume test

Start a fresh backend, fill it through the API, then load it. Restart the backend to clear it.

```bash
# in backend/
uv run uvicorn app.main:app --port 8000
# in another terminal, in backend/ (the load check runs for five minutes)
uv run python -m scripts.seed_volume --meetings 500 --tasks 2000
uv run python -m scripts.load_check --people 50
```

The specification, plan, and tasks are in [specs/001-meeting-action-tracker/](specs/001-meeting-action-tracker/). The requirements document and mockup are in [docs/](docs/).
