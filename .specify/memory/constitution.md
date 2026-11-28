# Meeting Action Tracker (MAT) Constitution

## Core Principles

### I. Frontend and Backend Separation

- The frontend and backend MUST live in separate top-level directories (`frontend/` and
  `backend/`), each with its own dependencies, build, and tests.
- They MUST communicate only through the documented REST API. The frontend MUST NOT access the
  database, and the two MUST NOT import each other's source code.
- The backend MUST NOT render application UI.

**Rationale**: A single explicit contract lets each side change and be tested independently.

### II. React Component Architecture with API Services

- The UI MUST be built from React function components and hooks, written in TypeScript.
- Each component MUST have one clear responsibility. Logic shared by several components MUST be
  extracted into hooks or utilities.
- All HTTP calls MUST go through a dedicated API service layer. Components MUST NOT call `fetch`
  or an HTTP client directly.
- API services MUST expose typed request and response shapes that match the backend contract.

**Rationale**: Keeping presentation apart from communication makes components reusable and
testable, and confines API changes to one place.

### III. Layered FastAPI Backend

- The backend MUST follow the flow Controller → Service → Repository → Database. FastAPI path
  operations in routers are the Controller layer.
- Controllers MUST only handle HTTP concerns: parsing, schema validation, calling a service, and
  mapping results to responses.
- Services MUST hold all business logic and MUST NOT depend on HTTP request or response objects.
- Repositories MUST be the only layer that queries or writes the database, and MUST NOT contain
  business rules.
- A layer MUST call only the layer directly below it. Controllers MUST NOT call repositories.
- Dependencies between layers MUST be injectable so that tests can replace them.

**Rationale**: Strict layering gives every rule one home and keeps it testable.

### IV. Central Database as Single Source of Truth

- All shared data (people, meetings, attendees, tasks, and statuses) MUST be stored in one central
  database owned by the backend.
- "Local database" means local to the backend host. Every person, session, and device MUST read
  and write the same data through the API.
- A change MUST be persisted before the API reports success, and MUST appear in the next read by
  any session.
- Relationships and required fields MUST also be enforced by database constraints.
- Data MUST survive a backend restart. In-memory storage is permitted only in tests.

**Rationale**: MAT is a collaboration tool; it fails if people see different copies of the data.

### V. No Browser Storage as Primary Data Source

- `localStorage`, `sessionStorage`, IndexedDB, cookies, and in-memory frontend state MUST NOT be
  the primary or authoritative store for shared data.
- Browser storage MAY hold only the current session's entered name and UI preferences.
- Views MUST load shared data from the API. Frontend caches and optimistic updates MUST be
  reconciled with the backend response and rolled back when a request fails.
- Offline editing MUST NOT be introduced.

**Rationale**: Browser data is private to one device and silently diverges from the workspace.

### VI. Name-Based Identification Only

- A person MUST be identified solely by the name they enter. The product MUST NOT include login,
  passwords, authentication, tokens that prove identity, or Admin or User roles.
- Requests that depend on who is acting MUST carry the current name, and the backend MUST apply
  one name normalization and matching rule everywhere.
- "Meeting creator" and "task assignee" are relationships to a record, not roles.
- Documentation MUST NOT describe name-based identification or the permission checks built on it
  as secure. Anyone can type any name.

**Rationale**: This is a deliberate MVP simplification. It is unsuitable for sensitive data, and
replacing it requires a constitution amendment.

### VII. RESTful APIs with Explicit DTOs

- APIs MUST be resource-oriented, use plural nouns, and use HTTP methods and status codes
  according to their meaning.
- Every endpoint MUST declare Pydantic request and response models. Database entities MUST NOT be
  accepted or returned directly.
- Errors MUST use one consistent response shape. Status codes MUST distinguish invalid input
  (422), a disallowed action (403), a missing resource (404), and a state conflict (409).
- The generated OpenAPI document MUST accurately describe the API.
- A breaking contract change MUST update the backend, frontend, and tests in the same change.

**Rationale**: Explicit contracts prevent accidental data exposure and frontend/backend drift.

### VIII. Backend Enforces Business Rules

- Every rule in Defined Business Rules MUST be enforced by the backend, in the service layer, with
  database constraints as an additional safeguard where possible.
- Frontend validation and hidden or disabled controls MAY improve usability but MUST NOT be the
  only enforcement.
- A rejected request MUST leave stored data unchanged and return a clear error.

**Rationale**: The API can be called without the UI, so only backend enforcement is reliable.

### IX. Responsive Desktop and Mobile

- Every screen MUST be fully usable at viewport widths from 360px to desktop sizes, and MUST be
  verified at 360px and 1280px at minimum.
- Pages MUST NOT require horizontal scrolling. Multi-column layouts, including the task board,
  MUST adapt to narrow screens.
- Every action MUST work with touch. Drag-and-drop MUST NOT be the only way to change a status.
- Controls MUST be keyboard accessible, have visible labels or accessible names, and MUST NOT rely
  on color alone to convey meaning.

**Rationale**: People update tasks from phones as well as desktops.

### X. Modular, Readable, Maintainable, Testable Code

- Modules MUST have a single clear responsibility and descriptive, consistent names.
- Frontend code MUST pass TypeScript strict mode, linting, and formatting checks. Backend code
  MUST use type hints and pass linting, formatting, and type checks.
- Duplicated business logic MUST be consolidated.
- Configuration such as the database location and API base URL MUST NOT be hard-coded.
- New dependencies and abstractions MUST serve a current requirement; speculative ones MUST NOT be
  added.

**Rationale**: A small MVP stays easy to change only when it stays simple and consistent.

### XI. Business Rules Are Inviolable

- Every feature specification and plan MUST be checked against Defined Business Rules and this
  constitution before implementation.
- A feature that conflicts with a rule MUST be changed or rejected, unless the constitution is
  amended first.
- Out-of-scope capabilities MUST NOT be added without an approved scope change: roles,
  authentication, admin or user-management screens, comments, attachments, notifications, email
  or calendar integration, recurring meetings, analytics, reports, AI features, and multiple
  organizations.

**Rationale**: Rules that features may bypass stop being rules.

### XII. Critical Workflows and API Behavior Are Tested

- Every business rule MUST have automated tests for the allowed case and, where the rule can be
  violated, the rejected case.
- Every API endpoint MUST have tests for success and failure behavior, covering status codes,
  response shape, and persisted effects.
- The critical workflow MUST be covered end to end at API level: enter a name, create a meeting
  with attendees, add and assign tasks, find them under another name, change status, and confirm
  that the creator sees the change.
- Frontend tests MUST cover name entry, meeting creation, task assignment, My Tasks filtering,
  status changes, and error display.
- Every bug fix MUST include a test that fails without the fix.

**Rationale**: These workflows are the product; a regression in any of them makes MAT unusable.

## Defined Business Rules

These are the agreed business rules of the product.

| ID | Rule |
|-------|------|
| BR-01 | A person MUST enter a non-empty name to use MAT. |
| BR-02 | Anyone who has entered a name can create a meeting. |
| BR-03 | A meeting requires a title and a date, and records its creator's name. |
| BR-04 | Attendees are added to a meeting by name. |
| BR-05 | The calendar is shared: everyone can see and open every meeting and its tasks. |
| BR-06 | Previous meetings remain accessible to their attendees. |
| BR-07 | Only the meeting creator can add, assign, edit, or delete that meeting's tasks. |
| BR-08 | Every task belongs to exactly one meeting. |
| BR-09 | Every task has exactly one assignee, who is an attendee of that meeting. |
| BR-10 | A task status is exactly one of To Do, In Progress, or Completed. |
| BR-11 | A new task starts as To Do. |
| BR-12 | Only the assignee can change a task's status. |
| BR-13 | My Tasks shows only tasks assigned to the current name. |

Navigation MUST be limited to Calendar, My Tasks, and Previous Meetings, in addition to the name
entry screen and views opened from these destinations.

## Technology Stack and Architectural Constraints

| Concern | Standard |
|---------|----------|
| Frontend | React with TypeScript |
| Backend | Python with FastAPI and Pydantic |
| Data access | SQLAlchemy, used only inside repositories |
| Database | SQLite, file-based and local to the backend host |
| Schema changes | Versioned migrations using Alembic |
| Communication | REST APIs with JSON payloads |
| Backend tests | pytest with FastAPI's test client and an isolated test database |
| Frontend tests | Vitest with React Testing Library |

- SQLite foreign key enforcement MUST be enabled on every connection.
- Dependency versions MUST be pinned or locked.
- Replacing any item in this table requires a constitution amendment.
- Visual design follows the appearance requirements in the feature specification. Where any
  design reference differs from Defined Business Rules, the rules prevail.

## Quality Standards and Development Workflow

- Work MUST follow the Spec Kit sequence: specify, plan, tasks, implement. Ambiguous requirements
  MUST be clarified in the specification before implementation.
- Each plan MUST include a Constitution Check that identifies the affected principles and business
  rules. Any deviation MUST be resolved or covered by an amendment before implementation.
- A change is complete only when:
  1. The backend and frontend tests pass.
  2. Linting, formatting, type checks, and the frontend build pass.
  3. New or changed behavior has tests as required by Principle XII.
  4. Changed screens are verified at the widths required by Principle IX.
  5. API documentation and setup instructions reflect the change.
- Tests MUST NOT be skipped, disabled, or weakened to make a change pass.
- Reviews MUST check layering, DTO use, backend rule enforcement, and test coverage of rules.
- The UI MUST show clear loading, empty, and error states for data fetched from the API.

## Governance

- This constitution supersedes other project practices and guidance. When a specification, plan,
  task list, or design reference conflicts with it, the constitution prevails.
- Amendments MUST be made in this file, state their reason and impact, be approved by the project
  owner, and include any needed migration of existing specifications, plans, code, and tests.
- Versions follow semantic versioning: MAJOR for removing or redefining a principle or business
  rule incompatibly; MINOR for adding or materially expanding a principle, rule, or section;
  PATCH for clarifications and wording fixes.
- Compliance MUST be checked at planning and again during review of each change. Violations MUST
  be fixed before the change is considered complete.

**Version**: 1.0.1 | **Ratified**: 2026-11-28 | **Last Amended**: 2026-11-28
