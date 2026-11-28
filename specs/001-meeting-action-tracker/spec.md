# Feature Specification: Meeting Action Tracker (MVP)

**Feature Branch**: `001-meeting-action-tracker`

**Created**: 2026-11-28

**Status**: Draft

**Input**: A lightweight shared meeting and task management application covering name entry, a
shared calendar, meeting creation, meeting details, tasks, My Tasks, Previous Meetings, a shared
workspace, navigation, and responsive design.

**Source documents**: [requirements](../../docs/Meeting-Action-Tracker-BRD.docx) and
[mockup](../../docs/meeting-action-tracker-mockup.html).

**Governed by**: the project constitution (business rules BR-01 to BR-13).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Enter a name and share meetings on a calendar (Priority: P1)

A person opens MAT, types their name, and sees a monthly calendar shared by everyone. They pick a
date, create a meeting with a title and attendee names, and open it. Anyone else who opens MAT, on
any device, sees the same meeting on that date and can open it.

**Why this priority**: The shared meeting is the foundation for everything else. On its own it
already gives a group one common view of what is scheduled and who is attending.

**Independent Test**: In one session enter "Sheba" and create "Project Discussion" with attendees
Sheba, Rahul, and John. In a second session enter "Rahul" and confirm the meeting appears on the
same date with the same details.

**Acceptance Scenarios**:

1. **Given** a person has just opened MAT, **When** they enter a name and continue, **Then** they
   see the current month of the shared calendar with their name shown.
2. **Given** the name field is empty or contains only spaces, **When** the person tries to continue,
   **Then** they stay on name entry and are told a name is required.
3. **Given** a person is on the calendar, **When** they choose the previous or next month, **Then**
   that month is shown with its meetings.
4. **Given** a person selects a date, **When** the meeting form opens, **Then** the date is
   pre-filled and the person's own name is pre-listed as an attendee.
5. **Given** the form has a title, date, and attendee names, **When** the person creates the
   meeting, **Then** it is saved with a unique ID and the creator's name, appears on that date, and
   its details are shown.
6. **Given** the title or date is missing, **When** the person submits, **Then** no meeting is
   created, the missing field is identified, and the other entries are kept.
7. **Given** Sheba created a meeting, **When** any other person views that month in another session,
   **Then** they see the meeting and can open its title, date, attendees, and tasks.
8. **Given** "Rahul" is already known, **When** someone enters "rahul", **Then** they are treated as
   the same person and the name is shown as "Rahul".

---

### User Story 2 - Meeting creator manages tasks (Priority: P2)

The person who created a meeting opens it and adds action items, each assigned to one attendee.
They can later correct a task's title, reassign it, or delete it. Everyone else can read the tasks
but cannot change the list.

**Why this priority**: Assigned action items turn a calendar entry into trackable work. It depends
only on meetings existing.

**Independent Test**: As the creator, add, edit, reassign, and delete tasks in a meeting. As another
person, open the same meeting and confirm the tasks are visible and cannot be added, edited, or
deleted.

**Acceptance Scenarios**:

1. **Given** Sheba is viewing a meeting Sheba created, **When** Sheba adds "Prepare presentation"
   assigned to Rahul, **Then** the task appears in the meeting with assignee Rahul and status To Do,
   and the task count increases.
2. **Given** the creator is adding or editing a task, **When** they choose an assignee, **Then** only
   that meeting's attendees are offered and exactly one can be chosen.
3. **Given** the task title is empty or no assignee is chosen, **When** the creator saves, **Then**
   nothing changes and the missing information is identified.
4. **Given** an existing task, **When** the creator changes its title or assignee, **Then** the
   change is saved and its status stays the same.
5. **Given** an existing task, **When** the creator chooses delete and confirms, **Then** the task is
   removed from the meeting and from the assignee's My Tasks.
6. **Given** Rahul is viewing a meeting Sheba created, **When** the meeting is shown, **Then** no
   controls to add, edit, or delete tasks are available, and any attempt to do so is rejected with
   no change.

---

### User Story 3 - Assignee tracks work in My Tasks (Priority: P3)

A person opens My Tasks and sees only the tasks assigned to their name, across all meetings, in
three columns: To Do, In Progress, and Completed. They move a task by dragging it or by choosing a
status directly, and others see the new status.

**Why this priority**: Status tracking closes the loop between a meeting and the work that follows.
It depends on tasks having been assigned.

**Independent Test**: With tasks assigned to several people, enter "Rahul", confirm only Rahul's
tasks are listed, move one through the statuses by both methods, and confirm the creator sees the
new status in the meeting.

**Acceptance Scenarios**:

1. **Given** tasks are assigned to Rahul, Sheba, and John, **When** Rahul opens My Tasks, **Then**
   only Rahul's tasks appear, each under its current status with its meeting title.
2. **Given** a task in To Do, **When** Rahul drags it to In Progress, **Then** it moves to that
   column and the new status is saved.
3. **Given** any of Rahul's tasks, **When** Rahul picks a status with the direct status control,
   **Then** the task moves to the matching column and the status is saved.
4. **Given** Rahul completed a task, **When** Sheba opens or reloads the meeting, **Then** it shows
   Completed.
5. **Given** a completed task, **When** Rahul moves it back to To Do or In Progress, **Then** the
   change is accepted.
6. **Given** a person is viewing a meeting, **When** a task there is assigned to them, **Then** they
   can change its status; for tasks assigned to others the status is read-only, and any attempt to
   change it is rejected.
7. **Given** a status change cannot be saved, **When** the failure occurs, **Then** the task returns
   to its saved status and the person is told the change was not saved.
8. **Given** a task card in My Tasks, **When** the person selects it, **Then** its meeting opens.

---

### User Story 4 - Revisit previous meetings (Priority: P4)

A person opens Previous Meetings to find a past meeting they attended or created without browsing
the calendar, sees each meeting's title, date, and task count, and opens one to review its tasks.

**Why this priority**: It is a convenient second route to information already available through the
calendar.

**Independent Test**: With meetings dated before, on, and after today, some including the current
person and some not, open Previous Meetings, check the listed entries and task counts, and open one.

**Acceptance Scenarios**:

1. **Given** the person attends or created meetings dated before today, **When** they open Previous
   Meetings, **Then** each shows its title, date, and current task count, most recent date first.
2. **Given** a meeting dated today or later, **When** the person opens Previous Meetings, **Then** it
   is not listed and remains available on the calendar.
3. **Given** a past meeting the person neither attends nor created, **When** they open Previous
   Meetings, **Then** it is not listed and remains available on the calendar.
4. **Given** a listed meeting, **When** the person selects it, **Then** its details and tasks are
   shown.
5. **Given** no meeting qualifies, **When** the person opens Previous Meetings, **Then** a clear
   empty message is shown.

---

### User Story 5 - Use MAT on a phone or a desktop (Priority: P5)

A person uses every part of MAT comfortably on a narrow phone screen as well as on a desktop, with
a consistent visual design.

**Why this priority**: It widens where MAT is useful. It applies to every screen delivered by the
earlier stories.

**Independent Test**: Complete the end-to-end walkthrough once at a 360-pixel-wide screen using
touch only, and once on a desktop screen.

**Acceptance Scenarios**:

1. **Given** a 360-pixel-wide screen, **When** any screen is shown, **Then** all content and actions
   are usable without scrolling sideways.
2. **Given** a narrow screen, **When** the person is using MAT, **Then** Calendar, My Tasks, and
   Previous Meetings are reachable from a bottom navigation bar.
3. **Given** a narrow screen, **When** My Tasks is shown, **Then** the three status groups are
   rearranged to fit, and every status change can be made by tapping.
4. **Given** a narrow screen and a date with several meetings, **When** the person selects that date,
   **Then** they can reach every meeting on it and create another.

### Edge Cases

- A person tries to reach any screen without having entered a name: they are sent to name entry.
- The same attendee name is added twice to a meeting, even with different capitals or spacing: it
  is listed once.
- A meeting's date passes: from the following day it appears in Previous Meetings.
- A blank attendee name is entered: it is ignored.
- All attendees are removed before creating a meeting: the creator is saved as the only attendee.
- The creator removes their own name but adds others: the creator can still manage the tasks, but
  cannot be assigned one.
- A date holds more meetings than a calendar cell can show: all remain reachable.
- Titles or names are very long: input is limited, and displayed text never breaks the layout.
- Names contain apostrophes, accents, non-Latin characters, or symbols: the characters are saved
  and shown intact, and are never interpreted as page content or commands.
- The create button is pressed repeatedly: only one meeting or task is created.
- A task is reassigned while the previous assignee still has it on screen: their status change is
  rejected, they are told why, and their view refreshes.
- A task is deleted while someone else is viewing it: their next action on it reports that it no
  longer exists and their view refreshes.
- Two changes are made to the same task at nearly the same time: each is checked against the saved
  state, and the last accepted change is shown to everyone on their next view.
- A person opens a meeting that does not exist: a not-found message offers a way back to the
  calendar.
- The shared workspace cannot be reached: an error with a retry option is shown, typed input is not
  discarded, and nothing is presented as saved.
- A person switches names: nothing personal to the previous name remains on screen.

## Requirements *(mandatory)*

### Functional Requirements

#### Name entry and identity

- **FR-001**: The entry screen MUST show the product name, a name field, and a Continue action, with
  no password, sign-up, or role choice.
- **FR-002**: System MUST require a name of 1 to 50 characters, ignoring leading and trailing
  spaces, before any other screen is available (BR-01).
- **FR-003**: System MUST treat the entered name as the current person until they switch names or
  end the browser session, including across a page reload.
- **FR-004**: Every screen after entry MUST show the current name and offer a way to switch to
  another name.
- **FR-005**: System MUST treat names as the same person when they differ only in letter case,
  leading or trailing spaces, or repeated spaces between words (for example "rahul" and " Rahul ").
  This one rule MUST apply everywhere, and the first saved spelling MUST be the one displayed.

#### Shared calendar

- **FR-006**: System MUST show a monthly calendar, opening on the current month with today
  highlighted.
- **FR-007**: Users MUST be able to move to the previous and next month, with no limit on how far.
- **FR-008**: The calendar MUST show every meeting in the workspace on its date, whoever is viewing
  (BR-05).
- **FR-009**: Users MUST be able to select a date to create a meeting on it, and to open any meeting
  shown, including all meetings on a crowded date.
- **FR-010**: The calendar MUST also offer a create action that does not require choosing a date
  first.

#### Meetings

- **FR-011**: Any person who has entered a name MUST be able to create a meeting (BR-02).
- **FR-012**: A meeting MUST have a title of 1 to 120 characters and a valid calendar date, past or
  future (BR-03).
- **FR-013**: Users MUST be able to add and remove attendee names before creating a meeting, with
  the creator pre-listed and duplicates prevented (BR-04). A name that has been typed but not yet
  added when the meeting is created MUST be included.
- **FR-014**: System MUST save each meeting with a unique ID, title, date, creator name, and
  attendee list. A meeting with no listed attendees MUST be saved with the creator as attendee.
- **FR-015**: Meeting details MUST show the title, date, attendees, task count, and every task with
  its assignee and status, to any person (BR-05).

#### Tasks

- **FR-016**: Only the meeting creator MUST be able to add, edit, reassign, or delete that meeting's
  tasks; all other attempts MUST be rejected (BR-07).
- **FR-017**: Every task MUST have a unique ID, a title of 1 to 200 characters, exactly one meeting,
  exactly one assignee, and exactly one status (BR-08, BR-10).
- **FR-018**: A task's assignee MUST be an attendee of its meeting (BR-09).
- **FR-019**: A new task MUST start as To Do (BR-11).
- **FR-020**: Editing or reassigning a task MUST NOT change its status or move it to another
  meeting.
- **FR-021**: Deleting a task MUST require confirmation.

#### Task status and My Tasks

- **FR-022**: Only a task's assignee MUST be able to change its status, from any of the three
  statuses to any other; all other attempts, including by the meeting creator, MUST be rejected
  (BR-12).
- **FR-023**: My Tasks MUST show all tasks assigned to the current name across all meetings, and no
  others (BR-13).
- **FR-024**: My Tasks MUST group tasks into To Do, In Progress, and Completed, show each task's
  meeting title, show an empty message in an empty group, and open the meeting when a task is
  selected.
- **FR-025**: Users MUST be able to change status by dragging a task between groups and by a direct
  status control that works without dragging.
- **FR-026**: The assignee MUST also be able to change status from meeting details.

#### Previous Meetings

- **FR-027**: Previous Meetings MUST list exactly the meetings that the current person attends or
  created and that are dated before today, with title, date, and task count, ordered by most recent
  date first, and open details on selection (BR-06).

#### Shared workspace and feedback

- **FR-028**: All people, meetings, attendees, tasks, and statuses MUST be held in one central,
  shared workspace that is retained when sessions end, for as long as the system keeps running. A
  restart clears it. Data kept only on a person's device MUST NOT be the source of any of it.
- **FR-029**: A saved change MUST be visible to other sessions and devices the next time they open
  or reload the relevant screen.
- **FR-030**: Every business rule MUST be enforced by the shared system itself, not only by what a
  screen offers or hides. A rejected action MUST change nothing and explain why.
- **FR-031**: Screens MUST show clear loading, empty, success-or-failure, and error states.

#### Navigation, layout, and appearance

- **FR-032**: Navigation MUST offer only Calendar, My Tasks, and Previous Meetings, and show which
  is active. No Admin, User Management, Reports, Analytics, or Dashboard screens may exist.
- **FR-033**: All screens MUST be fully usable from 360 pixels wide to desktop widths, with touch
  and with a keyboard. On narrow screens, navigation MUST appear as a bottom bar.
- **FR-034**: The look MUST use: page background #F3F5F9; blue-teal #2C6E8E for primary actions
  and active items; cards with 14px rounded corners, a 1px #E3E7F0 border, and a soft two-layer
  shadow (offsets and blur 0 1px 2px and 0 6px 16px, in #141E32 at 4% and 6% opacity); the system
  font stack; 32px page padding on wide screens and at least 12px at the sides at 720px and
  narrower; at least 14px above and below the content of meeting headers, task and meeting rows,
  and status columns; name initials with per-person color accents; and distinct To Do, In Progress,
  and Completed colors. Faint text MUST keep a contrast of at least 4.5:1 against the page
  background. Meaning MUST NOT depend on color alone.

### Key Entities *(include if feature involves data)*

- **Person**: Someone known to the workspace by name. Has an internal ID and a name that is unique
  under the matching rule in FR-005. A person is recorded when they enter their name or are added as
  an attendee. Has no password or role.
- **Meeting**: A dated gathering. Has an ID, title, date, and creator (a Person). Has one or more
  attendees and zero or more tasks.
- **Attendance**: The link between a Person and a Meeting they attend. A person appears at most once
  per meeting.
- **Task**: An action item. Has an ID, title, status (To Do, In Progress, or Completed), exactly one
  Meeting, and exactly one assignee, who must be an attendee of that meeting.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A first-time person gets from opening MAT to seeing the calendar in under 15 seconds.
- **SC-002**: A person can create a meeting with three attendees in under 1 minute, and add three
  assigned tasks to it in under 2 minutes.
- **SC-003**: The end-to-end walkthrough (Sheba and Rahul) completes successfully across two
  separate devices with no workaround.
- **SC-004**: 100% of saved changes appear in another session the next time it opens or reloads the
  relevant screen.
- **SC-005**: 100% of attempts to break a business rule are rejected with stored data unchanged.
- **SC-006**: My Tasks shows 100% of the current person's tasks and none belonging to anyone else.
- **SC-007**: With 500 meetings, 2,000 tasks, and 50 people active at once, 95% of screens show
  their content and saves are confirmed within 2 seconds. "Active" means that each person makes one
  request every 5 seconds on average, four reads for every save, sustained for 5 minutes.
- **SC-008**: Every acceptance scenario can be completed on a 360-pixel-wide touch screen and on a
  desktop screen, with no sideways scrolling.
- **SC-009**: At least 90% of first-time people change a task's status on their first attempt
  without help.

## Assumptions

- This is a demo: stored data does not need to survive a restart of the system.
- MAT serves a small, trusted group. Name entry is not secure authentication: anyone can type any
  name, and creator and assignee restrictions rely on that trust.
- Meetings have a date but no time of day, duration, or location. The calendar week starts on
  Sunday.
- "Today" is the current date on the viewing person's device. A meeting therefore appears in
  Previous Meetings only from the day after its date, including in the end-to-end walkthrough.
- Attendees are chosen when a meeting is created. Changing attendees afterwards, and editing or
  deleting a meeting, are out of scope.
- Out of scope: login, passwords, roles, admin or user-management screens, dashboards, comments,
  attachments, notifications, email or calendar integration, recurring meetings, analytics, reports,
  AI features, multiple organizations, live on-screen updates without reload, and offline use.
- People have a network connection to the shared system and use a current web browser. The interface
  is in English.
