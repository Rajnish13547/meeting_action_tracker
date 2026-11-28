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

## Entities

Held in memory as immutable dataclasses. A change replaces the stored object.

| Entity | Fields |
|--------|--------|
| `Person` | `id`; `name` (first saved spelling, 1 to 50); `name_key` (matching key, unique) |
| `Meeting` | `id`; `title` (1 to 120); `meeting_date`; `creator` (Person); `attendees` (Persons in listed order, no repeats, at least one) |
| `Task` | `id`; `meeting_id`; `title` (1 to 200); `assignee` (an attendee); `status` (`TODO`, `IN_PROGRESS`, `COMPLETED`) |

IDs are positive integers that only increase and are never reused. A person is recorded when they
enter their name, create a meeting, or are listed as an attendee, and is never renamed or deleted.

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

| Rule | Service check | Failure |
|------|---------------|---------|
| BR-01 name required | `resolve_actor` in every service operation; `PersonService.enter` | 422 `NAME_REQUIRED` |
| BR-02 anyone creates | No restriction beyond a name | none |
| BR-03 title, date, creator | `MeetingService.create` validates title and date; creator taken from the actor | 422 |
| BR-04 attendees by name | `MeetingService.create` | 422 |
| BR-05 shared visibility | No ownership filter on reads | none |
| BR-06 previous accessible | Previous list includes attended meetings | none |
| BR-07 creator manages tasks | `TaskService` create, update, delete | 403 `NOT_MEETING_CREATOR` |
| BR-08 one meeting per task | No operation moves a task | 422 on unknown field |
| BR-09 one attendee assignee | `TaskService` create, update | 422 `ASSIGNEE_NOT_ATTENDEE` |
| BR-10 three statuses | `TaskService.change_status` parses the value | 422 |
| BR-11 starts To Do | Service sets it; create request has no status | 422 on unknown field |
| BR-12 assignee changes status | `TaskService.change_status` | 403 `NOT_TASK_ASSIGNEE` |
| BR-13 own tasks only | Query filtered by actor; no person parameter | none |


Meetings having at least one attendee is guaranteed by the service.

## Main reads

| Use | Filter | Order |
|-----|--------|-------|
| Calendar | `meeting_date` between `from` and `to` | date, id |
| Meeting detail | Meeting by ID with its tasks | attendees as listed; tasks by id |
| Previous meetings | `meeting_date` before `before`, and actor is creator or attendee; task count per meeting | date descending, id descending |
| My tasks | assignee matches the actor | meeting date, task id |
