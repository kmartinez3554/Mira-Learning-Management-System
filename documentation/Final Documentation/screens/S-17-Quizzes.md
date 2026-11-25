## Purpose

Lists every quiz in a course. Teachers use it to create a quiz and to open one for viewing or editing. Students use it to see what is assigned, when it is due, how many attempts are left, and to start them.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/quizzes/

Access: The course teacher, students enrolled in the course, and graders assigned to the course.

Drafts are visible only to the course teacher. A user who is none of the above is redirected to their course list.

## Screenshots
![alt text](image-7.png)
![alt text](image-8.png)

### Empty State
![alt text](image-9.png)
![alt text](image-10.png)

### As A Student
![alt text](image-11.png)
![alt text](image-12.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Create Quiz Button | Expands the Create Quiz form below the page heading. | Teacher only. |
| Create Quiz Form | Collapsible panel to create quizzes. When created, reloads with a "Quiz created." message. It asks for exactly the same fields as the Edit Quiz form (documented on S-19). | Teacher only, as on S-19. |
| Quiz Created Message | Confirms that a quiz was created. | Shown only after a successful create. |
| Search Field | Filters quizzes by name using fuzzy matching. | Optional. |
| Status Filter | Draft, Published or Closed for teachers; Published or Closed for students. | Optional. |
| Due Date Filter | Due this week, Upcoming, Past due or No due date. | Optional. |
| Number of Attempts Filter | Attempts left, Unlimited attempts or No attempts left. | Optional, students only. |
| Filter Button | Applies the selected filters. | None. |
| Clear Link | Resets every filter. | Shown only while a filter is active. |
| Quiz Card | Clicking opens S-18 for teachers and graders, and S-20 for students. Shows quiz status, overdue, description, points, and due date. | None. |
| View Quiz Button | Opens S-18. | Teacher and grader only. |
| Edit Button | Opens S-19. | Teacher only. |
| Start / Resume / Try Again / View Result Button | Opens S-20. Label changes if an attempt is in progress, attempts remain, or whether the quiz is past due. | Hidden when the quiz is past due and was never attempted. |
| Attempts Remaining Text | Shows "N attempts left", "Unlimited attempts", or an "In progress" badge with the attempt number. | None. |
| Empty State Message | Shows "No quizzes available." or "No quizzes match your search criteria." | When the list has no cards. |

## Data

Reads Quiz data for the course, plus the student's (if applicable) QuizAttempt records to show attempts remaining, any attempt still in progress, and the latest submitted attempt.

## Navigation

Users arrive here from the course dashboard.

From this page, users can navigate to:

- S-18-Quiz Submissions
- S-19-Edit Quizzes
- S-20-View Quiz before taking
- S-21-Quiz Taking

## Changes since the proposal

- Added a fuzzy search and filter bar for quizzes by name, status, due date and, for students, attempts left (TSQUIZ-5).
- Added an Unlimited attempts option plus attempts-left counters on each card (TQUIZ-3, SQUIZ-1).
- Students now sees a View result button instead of a Start button once a quiz is past due.
- Retakes only include questions the student has not already answered correctly (TQUIZ-9).

## Known Issues

No known issues