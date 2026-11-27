## Purpose

The quiz page for a student. It shows the quiz details, lets the student start their next attempt, and when an attempt is been submitted, the student can see their results on the same page.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/take/

Access: Students enrolled in the course. The course teacher is redirected to S-18. Users who are not enrolled are redirected to their course list.


## Screenshots
### Student Quiz Completed
![alt text](image-17.png)
![alt text](image-18.png)

### Student Quiz Starting
![alt text](image-21.png)
![alt text](image-22.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back to Quizzes Link | Returns to S-17. | None. |
| Quiz Info | Shows the quiz title, course, number of questions, due date, attempts left, and a "Closed" badge if the quiz is past due. | None. |
| Quiz Description | Shows the Description for the quiz. | None. |
| Start attempt N Button | Starts the next attempt and opens the first question on S-21. | Only when the quiz is open, has questions, has attempts, and has at least one question the student has not answered correctly. |
| Submitted Result | Shows the grade and the quiz review of the latest attempt. This is the same as on S-22. | Shown when no attempt is in progress and at least one attempt was submitted. |
| Quiz Unavailable Message | States that the quiz is closed, past due, out of attempts, or has no questions. | Shown when no attempt can start. |

## Data

Reads the Quiz and the student's QuizAttempt records. Starting an attempt skips all questions already answered correctly. The result shown after a submission is built from the question results.

## Navigation

Users arrive here from S-17 by pressing Start quiz, Resume quiz, Try Again or View Result.

From this page, users can navigate to:

- S-21-Quiz Taking (automatically, after starting an attempt or when an attempt is already in progress)
- S-17-Quizzes

## Changes since the proposal

- Next attempts now only show questions the student has not answered correctly (TQUIZ-9).
- Unlimited attempts support is added (TQUIZ-3).
- Attempts are submitted automatically with their saved answers after the due date (SQUIZ-4).

## Known Issues

No known issues
