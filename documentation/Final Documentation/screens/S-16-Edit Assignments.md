## Purpose

The Edit Assignment page lets a teacher change an existing assignment's title, description, due date, points, attached file, and status.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/assignments/{assignment_#}/edit/

Access: Only the course's teacher. Students, graders, and other teachers are redirected to the course list.

## Screenshots

### Edit Assignment Form
![Edit Assignment Form](S-16-Edit-Assignment.png)

### Phone View (375px)
![Phone View](S-16-Edit-Assignment-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back to Assignments Link | Returns to S-13 Assignments without saving. | None |
| Title Field | Changes the assignment title. Pre-filled with the current title. | Required. 200 characters maximum. |
| Description Field | Changes the description. | Optional. |
| Due Date Field | Changes or clears the due date and time. | Optional. Must be a valid date and time. |
| Points Field | Changes the points possible. | Required. Must be at least 1. |
| File for Students Field | Uploads, replaces, or clears the file students download. | Optional. |
| Status Field | Sets the assignment to Draft or Published. A closed assignment also shows Closed. | Required. |
| Save Changes Button | Saves the changes and returns to S-13 Assignments with "Assignment updated." | All fields must be valid. Errors are shown under each field. |
| Cancel Button | Returns to S-13 Assignments without saving. | None |

## Data

Tables: Reads and writes `assessments_assignment`. Writes `notifications_notification` when a draft is published. See [schema.md](../schema.md).

The page reads the assignment and pre-fills the form with its current values. Saving updates that Assignment record.

If the status changes from Draft to Published, every enrolled student gets a "New assignment" notification and email.

## Navigation

Users arrive at the Edit Assignment page from the Edit button on an assignment card in S-13 Assignments.

From the Edit Assignment page, users can navigate to:

- S-13-Assignments (Save, Cancel, or Back)

## Changes since the proposal

No Changes

## Known Issues

No known issues
