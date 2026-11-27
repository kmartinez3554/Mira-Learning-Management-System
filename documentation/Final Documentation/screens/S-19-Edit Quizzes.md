## Purpose

Allows the course teacher to change a quiz after it has been created. Title, description, due date and time, points, attempts and status are changeable. Create Quiz panel on S-17 asks for the same info.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/edit/

Access: The course teacher only. Students, graders and other users are redirected to their course list.

## Screenshots

### Teacher
![alt text](image-15.png)
![alt text](image-16.png)
## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back Link | Returns to the quiz on S-18. | None. |
| Page Header | Shows "Edit Quiz", the course name, the section and the current status badge. | None. |
| Title Field | Name of the quiz. | Required. |
| Description Field | Description for the quiz. | Optional. |
| Due Date Field | Date the quiz closes. | Optional. |
| Due Time Field | Time the quiz closes on the due date. | Optional, defaults to 11:59 PM when a due date is set. |
| Points / Weight Field | Points/weight the quiz is worth. | Required. |
| Attempts Allowed Field | Number of attempts for each student. | Required unless Unlimited attempts is checked, at least 1. |
| Unlimited Attempts Checkbox | Gives students unlimited attempts. | If checked, Attempts Allowed is unlimited. |
| Status Dropdown | Draft or Published. | Required. |
| Save Changes Button | Saves the quiz and returns to S-18 with a "Quiz updated." message. | All fields above. |
| Cancel Button | Returns to S-18 without saving. | None. |

## Data

Loads the existing Quiz data into the form. Saving updates the Quiz data.

## Navigation

Users arrive here from S-17 or S-18.

From this page, users can navigate to:

- S-18-Quiz Submissions


## Changes since the proposal

- An Unlimited attempts option was added (TQUIZ-3).
- The due time is now optional and falls back to 11:59 PM if left blank. 

## Known Issues

No known issues
