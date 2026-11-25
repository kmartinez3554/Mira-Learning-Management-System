## Purpose
The Notifications page allows users to view updates and alerts related to their courses, assignments, quizzes, and other activities in Mira.

## Route and Access
Access: Users with access to the course can view its notifications.

http://localhost:8000/notifications/{course_id}/

## Screenshots
### Notifications Page

![Notifications Page](S-29-Notifications.png)

## Elements and Action
| Element | Action | Validation |
|---|---|---|
| Notifications List | Displays notifications for the user. | Only relevant notifications are shown. |
| Notification Message | Displays information about the update or activity. | None. |
| Read/Unread Status | Shows whether a notification has been viewed. | Based on the user's activity. |
| Notification Link | Takes users to the related course content. | User must have access to the content. |
| Mark as Read | Allows users to mark notifications as read. | User must own the notification. |

## Data
The Notifications page displays alerts related to course activities.

Each notification is associated with a user and may reference a course, assignment, quiz, or discussion.

Notification information includes the message, creation date, and read/unread status.
## Changes since the proposal

No Changes

## Known Issuess

No known issues