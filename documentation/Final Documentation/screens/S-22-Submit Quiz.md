## Purpose

Shows the quiz completion page after submitting. A student sees the grade for that attempt and a review of each question with their own answer and if it was correct.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/take/?submitted=1

Access: Students enrolled in the course who have submitted an attempt for the quiz.

This is the same page as S-20 when submitted.

## Screenshots

### Student Fully Completed Quiz
![alt text](image-23.png)
![alt text](image-24.png)

### Student Partly Completed Quiz With Extra Attempts
![alt text](image-25.png)
![alt text](image-26.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back to Quizzes Link | Returns to S-17. | None. |
| Quiz Submitted Message | Verifies the attempt was submitted. | Shown after a submission. |
| Grade Section | Shows the score and grade. | Shows "N/A" if grading is pending. |
| Your Answers Section | Lists every question with the student's answer and the points gained/lost. | None. |
| Correct Badge | If a question is answered correctly. | None. |
| Incorrect Badge | If a question is answered incorrectly. | None. |
| Needs Teacher Review Badge | If there is a written answer that the auto-grader does not grade. | None. |
| Teacher Graded Badge | Shows the points a teacher gave for a manually reviewed answer. | None. |
| Correct Answer Line | Shows the answer key for that question. | Only on the final attempt, for an answer that was marked incorrect. |
| Attempt History List | Lists each completed attempt with its number, submission time + score. | Shown if more than one attempt is submitted. |

## Data

Reads the QuizAttempt score, points possible and grading status, and the question results.

## Navigation

Users arrive here after pressing Submit Quiz on S-21.

From this page, users can navigate to:

- S-17-Quizzes
- S-21-Quiz Taking

## Changes since the proposal

- The submitted page shows info like pending grading, failed grading, teacher reviewed answers and graded answers (QAUTO-2, QAUTO-3).
- The answer key is only revealed on the final attempt after grading is finalized, so a retake is not spoiled (TQUIZ-9).
- Points awarded per question are shown next to each badge.
- Attempt history was added so a student can see every submitted attempt.

## Known Issues

No known issues
