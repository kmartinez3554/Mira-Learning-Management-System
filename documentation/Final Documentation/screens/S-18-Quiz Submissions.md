## Purpose

Shows a single quiz to the course teacher with all the questions, if its published, and students grades for the specific quiz.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/

Access: The course teacher has access. Anyone else is redirected to their course list.

## Screenshots

### Teacher 
![alt text](image-13.png)
![alt text](image-14.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back to Quizzes Link | Returns to S-17. | None. |
| Quiz Info | Shows the quiz title, course name, section, points, due date, status and description. | None. |
| Publish Button | Publishes the draft quiz. | Draft quizzes, teacher only. |
| Unpublish Button | Unpublishes the published quiz. | Published quizzes, teacher only. |
| Add Existing Dropdown | Lists the question bank problem types. Selecting one opens the add-existing for that type, e.g, `/quizzes/{quiz_#}/add-existing/?type=true_false`. | Draft quizzes, teacher only. |
| Edit Quiz Button | Opens S-19. | Teacher only. |
| Delete Quiz Button | Opens a confirmation form. | Teacher only. |
| Delete Quiz Confirmation | Deletes the quiz, then returns to S-17 with a "Quiz deleted." message. | Stopped if the quiz already has student attempts. |
| Question List | List of the quiz questions each showing topic, question, problem type and points. | None. |
| Delete Question Button | Opens a confirmation form. | Teacher only. |
| Delete Question Confirmation | Removes the question and returns a "Question removed." message. | Teacher only. |
| Empty Questions Message | Tells the teacher to use "Add Existing" when the quiz has no questions yet. | Shown when the question list is empty. |
| Completion Summary | Shows "X of N students completed this quiz." | Teacher only. |
| Completion Table | One row per enrolled student with name and email, a status (Completed, In progress, Not completed) and the score. | Teacher only. |
| View Results Link | Opens the result page for that student's attempt. | Teacher only. |

## Data

Reads the Quiz, its QuizQuestion, and the QuizAttempt records of every student to create the completion table.

## Navigation

Users arrive here from S-17 or from the course dashboard navigation.

From this page, users can navigate to:

- S-17-Quizzes
- S-19-Edit Quizzes
- The add-existing question picker
- The per-attempt quiz result page

## Changes since the proposal

- Publish and Unpublish buttons were added (TQUIZ-5).
- Questions can be deleted one at a time from the quiz.
- "Add Existing" is a dropdown by problem type and appears when the quiz is a draft (QB-3).
- Deleting a quiz that already has student attempts is blocked with a message.
- The completion table now links to each student's submitted attempt (TQUIZ-4, TQUIZ-10).

## Known Issues

No known issues
