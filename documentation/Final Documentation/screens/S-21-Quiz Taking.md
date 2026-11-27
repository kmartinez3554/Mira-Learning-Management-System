## Purpose

Shows a single quiz question on its own page so the time spent on each question can be measured.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/take/q/{question_#}

Access: Students enrolled in the course who have an attempt in progress for that quiz. Without an open attempt, the student is redirected to S-20.

## Screenshots

### Student Quiz Taking
![alt text](image-19.png)
![alt text](image-20.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back to Quizzes Link | Returns to S-17. | None. |
| Question Header | Shows the quiz title, "Question X of N", how many are answered, the attempt number and the due date. | None. |
| Question Navigator | Numbered circles for every question. Answered questions get filled in and the current question is shown as a static circle. Click a circle to go to that question. | None. |
| Question Field | Renders the question respecting its problem type of multiple choice, true or false, arithmetic, or fill in the blank. | None. |
| Previous Button | Saves the current answer and opens the previous question. | Hidden on the first question. |
| Save Button | Saves the current answer and stays on the question. | None. |
| Next Button | Saves the current answer and opens the next question. | Hidden on the last question. |
| Submit Quiz Button | Saves the current answer then opens the submitted view on S-22. | None. |
| MathJax | Renders the math equations in questions. | None. |

## Data

Reads the QuizAttempt. Answers are saved by an auto-save and on each button press. Each time the page is opened a QuizQuestionTiming row is created or updated for that attempt and question with the seconds spent, the first opened time and a visit count, for the statistics page. Only questions the student has not already answered correctly in a previous attempt are shown.

## Navigation

Users arrive here from S-20, from the question navigator, or from the Previous and Next buttons.

From this page, users can navigate to:

- S-22-Submit Quiz
- S-17-Quizzes

## Changes since the proposal

- Questions are shown one per page instead of all on a single page (TSQUIZ-4).
- Time spent per question is tracked (TSQUIZ-1, TSQUIZ-2).
- Timing rows are linked to both the quiz attempt and the quiz question (TSQUIZ-3).
- Answers are auto-saved while typing.
- Questions answered correctly on an earlier attempt are skipped on a retake (TQUIZ-9).

## Known Issues

No known issues
