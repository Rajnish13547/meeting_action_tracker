# Data Model: Meeting Action Tracker (MVP)

**Date**: 2026-11-28 | **Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md)

## Relationships

```mermaid
erDiagram
    people ||--o{ meetings : creates
    people ||--o{ meeting_attendees : "attends through"
    meetings ||--|{ meeting_attendees : has
    meetings ||--o{ tasks : contains
    meeting_attendees ||--o{ tasks : "is assigned"
```

## Tables

### people (entity `Person`)

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | Primary key, autoincrement |
| name | TEXT | Not null; check length 1 to 50. First saved spelling, for display |
| name_key | TEXT | Not null, unique. Matching key (see Name rules) |

A person is created when they enter their name, create a meeting, or are listed as an attendee. The
name is never changed afterwards. People are never deleted.

### meetings (entity `Meeting`)

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | Primary key, autoincrement |
| title | TEXT | Not null; check length 1 to 120 |
| meeting_date | DATE | Not null; stored as `YYYY-MM-DD` |
| creator_id | INTEGER | Not null; references `people.id`, delete restricted |

Indexes: `meeting_date`; `creator_id`.

### meeting_attendees (entity `Attendance`)

| Column | Type | Constraints |
|--------|------|-------------|
| meeting_id | INTEGER | Not null; references `meetings.id`, cascade on delete |
| person_id | INTEGER | Not null; references `people.id`, delete restricted |
| position | INTEGER | Not null; order in which the attendee was listed |

Primary key: (`meeting_id`, `person_id`), so a person appears once per meeting. Index: `person_id`.

### tasks (entity `Task`)

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | Primary key, autoincrement |
| meeting_id | INTEGER | Not null; references `meetings.id`, cascade on delete |
| assignee_id | INTEGER | Not null |
| title | TEXT | Not null; check length 1 to 200 |
| status | TEXT | Not null; default `TODO`; check in (`TODO`, `IN_PROGRESS`, `COMPLETED`) |

Composite foreign key: (`meeting_id`, `assignee_id`) references
`meeting_attendees(meeting_id, person_id)`. The database itself therefore refuses an assignee who
is not an attendee (BR-09).

Indexes: (`meeting_id`, `assignee_id`); `assignee_id`.

## Name rules

1. Reject control characters other than whitespace.
2. Display name: trim, then collapse each run of whitespace to one space.
3. The display name must be 1 to 50 characters.
4. Match key: NFC(casefold(NFC(display name))).
5. Look a person up by match key. If found, keep the stored spelling; otherwise insert both values.

These rules live in one backend module and are used by name entry, attendee lists, and every
permission check.

## Input rules

| Input | Rule | Failure |
|-------|------|---------|
| Meeting title | Trimmed, 1 to 120 characters | 422 on `title` |
| Meeting date | Required, strict `YYYY-MM-DD`, a real calendar date | 422 on `date` |
| Attendees | Blanks ignored; duplicates by match key removed, first one kept; if none remain, the creator is the only attendee | 422 on a name that is too long or invalid |
| Task title | Trimmed, 1 to 200 characters | 422 on `title` |
| Assignee | Required person ID that attends the meeting | 422 `ASSIGNEE_NOT_ATTENDEE` |
| Status | One of the three values | 422 on `status` |

The creator is **not** added to a non-empty attendee list that omits them. The form pre-lists the
creator, who may remove themselves.

## Task status

New tasks are `TODO`. Every transition between the three values is allowed, by the assignee only.
Setting the current status again succeeds and changes nothing. Editing the title or assignee never
changes status.

| Value | Shown as |
|-------|----------|
| `TODO` | To Do |
| `IN_PROGRESS` | In Progress |
| `COMPLETED` | Completed |

## Where each rule is enforced

| Rule | Service check | Database safeguard | Failure |
|------|---------------|--------------------|---------|
| BR-01 name required | `resolve_actor` in every service operation; `PersonService.enter` | `people.name` check | 422 `NAME_REQUIRED` |
| BR-02 anyone creates | No restriction beyond a name | none | none |
| BR-03 title, date, creator | `MeetingService.create` validates title and date; creator taken from the actor | Not null, check | 422 |
| BR-04 attendees by name | `MeetingService.create` | Composite primary key | 422 |
| BR-05 shared visibility | No ownership filter on reads | none | none |
| BR-06 previous accessible | Previous list includes attended meetings | none | none |
| BR-07 creator manages tasks | `TaskService` create, update, delete | none | 403 `NOT_MEETING_CREATOR` |
| BR-08 one meeting per task | No operation moves a task | Not null foreign key | 422 on unknown field |
| BR-09 one attendee assignee | `TaskService` create, update | Composite foreign key | 422 `ASSIGNEE_NOT_ATTENDEE` |
| BR-10 three statuses | `TaskService.change_status` parses the value | Check constraint | 422 |
| BR-11 starts To Do | Service sets it; create request has no status | Column default | 422 on unknown field |
| BR-12 assignee changes status | `TaskService.change_status` | none | 403 `NOT_TASK_ASSIGNEE` |
| BR-13 own tasks only | Query filtered by actor; no person parameter | none | none |

Meetings having at least one attendee is guaranteed by the service.

## Main queries

| Use | Filter | Order |
|-----|--------|-------|
| Calendar | `meeting_date` between `from` and `to` | date, id |
| Meeting detail | Meeting by ID with creator, attendees, tasks, assignees | attendees by `position`; tasks by id |
| Previous meetings | `meeting_date` before `before`, and actor is creator or attendee; task count per meeting | date descending, id descending |
| My tasks | `assignee_id` is the actor; join meeting | meeting date, task id |

Repositories load related rows eagerly in a fixed number of queries. Model relationships refuse
lazy loading, so no other layer can trigger a query by accident.
