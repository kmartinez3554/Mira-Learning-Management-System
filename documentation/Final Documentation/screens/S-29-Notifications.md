## Purpose

The Notifications page shows a user every notification for one course, such as new assignments and quizzes, submissions, grades, and teacher announcements. Teachers can also send their own notification to the whole class or one student. A copy of every notification is emailed to Mailpit.

## Route and Access

Route: http://localhost:8000/notifications/{course_id}/

Access: The course's teacher, students enrolled in the course, and graders assigned to the course. Anyone else is redirected to the course list. Each user only sees their own notifications.

## Screenshots

### Notifications Page (Teacher)
![Notifications Page](S-29-Notifications.png)

### Phone View (375px)
![Phone View](S-29-Notifications-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Newest First / Oldest First Buttons | Sorts notifications by date. Newest first is the default. | None |
| Notification Item | Shows the title, message, and date. A "New" badge marks unread items. | Only the logged-in user's notifications for this course. |
| Open Link | Takes the user to the related page, such as the assignment, quiz, grades, or grading queue. | User must have access to that page. |
| Delete Button | Deletes the notification. | User can only delete their own notifications. |
| Send a Notification Form (teacher) | Sends a custom notification. The teacher chooses "Whole class" or one student, plus a title and an optional message. | Course teacher only. Title required (200 characters maximum). Message 2,000 characters maximum. |
| Send Button (teacher) | Sends the notification and shows "Notification sent to N students." | Title and a valid recipient required. |
| Empty Message | Shows "You have no notifications for this course." | Shown when there are none. |
| Dashboard Widget | On the course dashboard, shows the 5 most recent notifications, the unread count, and a "View all notifications" link to this page. | None |

## Data

Tables: Reads and writes `notifications_notification`. Reads `courses_course`, `courses_enrollment`, `courses_coursegrader`. See [schema.md](../schema.md).

Each Notification record stores the recipient, course, title, message, link, read status, and creation date. Opening this page marks the user's notifications as read.

Notifications are created automatically when:

- A teacher publishes an assignment or quiz (sent to enrolled students)
- A student submits an assignment (sent to the teacher and the course's graders)
- A grader proposes a grade (sent to the teacher)
- A teacher posts a grade or feedback (sent to the student)
- A student's overall grade drops below 50% from an assignment or a quiz (sent to the teacher, only once until it is read)
- A teacher sends one from this page

Each notification is also emailed through Mailpit with the subject "Mira: {title}" and a "View it in Mira" link.

## Navigation

Users arrive at the Notifications page from the Notifications tab in the course navigation, or from "View all notifications" on the course dashboard widget.

From the Notifications page, users can navigate to:

- S-13-Assignments, S-17-Quizzes, S-24-Grades, or S-25-Submissions Awaiting Grading (through Open links)
- S-10-Course Dashboard
- S-06-Mailpit

## Changes since the proposal

The mocked notification card on the course dashboard was replaced with a live widget, and copies of each notification are emailed through Mailpit.

## Known Issues

Notifications are marked read as soon as the page is opened. There is no way to mark one as unread again.
