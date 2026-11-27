## Purpose

The Submitted Assignments page shows the teacher which students have and haven't submitted an assignment, when they submitted, their score, and a link to download each submitted file.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/assignments/{assignment_#}/submissions/

Access: Only the course's teacher. Students, graders, and other teachers are redirected to the course list.

## Screenshots

### Submissions Table
![Submissions Table](S-15-Submitted-Assignments.png)

### Phone View (375px)
![Phone View](S-15-Submitted-Assignments-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back to Assignments Link | Returns to S-13 Assignments. | None |
| Assignment Header | Shows the title, course, section, points, due date, and status badge. | None |
| Completion Summary | Shows how many students submitted, for example "3 of 10 students submitted this assignment." | None |
| Student Column | Shows each enrolled student's name and email, sorted by name. | Enrolled students only. |
| Status Badge | Shows "Submitted" or "Not submitted." | None |
| Submitted Column | Shows the submission date and time. A "Late" badge appears if it was after the due date. | None |
| Score Column | Shows the score out of the points possible, "Not graded," or "Excused." | None |
| Download Button | Downloads the student's submitted file. | Course teacher only. Shown only when the submission has a file. |

## Data

Tables: Reads `assessments_assignment`, `assessments_submission`, `courses_enrollment`, `accounts_user`. Writes nothing. See [schema.md](../schema.md).

The page reads every enrollment for the course and matches each student to their Submission for this assignment, if one exists. It only reads data. Downloading streams the stored submission file and does not change any records.

## Navigation

Users arrive at the Submitted Assignments page from the Submissions button on an assignment card in S-13 Assignments.

From the Submitted Assignments page, users can navigate to:

- S-13-Assignments
- Other course tabs (Dashboard, Classlist, Quizzes, Grades, Notifications)

## Changes since the proposal

No Changes

## Known Issues

Only students currently enrolled in the course are listed. If a student is removed from the roster, their past submission is kept but no longer appears in this table.
