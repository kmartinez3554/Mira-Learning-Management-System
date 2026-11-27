## Purpose

The Grades page allows teachers to view student grades, track assignment and quiz scores, and see overall course grades.

## Route and Access
http://localhost:8000/courses/{course_id}/grades|Teachers/Students

Access: Teachers and students can access the Grades page.

Teachers can view grades for students in their courses, while students can only view their own grades.
## Screenshots

### Teacher Grades
![Teacher Grades](S-24-Grades-Teacher.png)

### Mobile View

![Grades Mobile View](S-24-Grades-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Student List | Displays students enrolled in the course. | Only enrolled students are shown. |
| Assignment Grades | Displays scores for student assignments. | Uses available assignment scores. |
| Quiz Grades | Displays scores from completed quizzes. | Uses available quiz scores. |
| Overall Course Grade | Displays each student's calculated course grade. | Based on graded coursework. |
| Search Bar | Allows teachers to search for students or assignments. | Filters matching results. |
| Status Filters | Allows teachers to filter submissions by grading status. | Only matching submissions are displayed. |
| Clear Filters | Removes the selected search and filters. | None. |

## Data

The Grades page displays student grades from assignments and quizzes.

Grade information comes from the course, enrollment, assignment submission, and quiz attempt records.

Overall grades are calculated using the available coursework and finalized scores.

## Navigation
Teachers can access the Grades page from the course dashboard.

From the Grades page, users can navigate to:

- S-07-Home
- S-10-Course Dashboard
- S-13-Assignments
- S-17-Quizzes

## Changes since the proposal

Added fuzzy search and grading status filters to help teachers find student submissions.

## Known Issues

No known issues