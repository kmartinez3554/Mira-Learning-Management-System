## Purpose
Allows teachers to browse, search, filter, and preview shared mathematical question templates and their answers to help them build assignments and quizzes for their courses.

## Route and Access

Route
- http://localhost:8000/courses/{course_id}/question-bank/

Access:
- Only authenticated teachers who own the requested course can access the Question Bank.
- Students, graders, and teachers attempting to access another teacher's course receive a 404 response.
- Users who are not logged in are redirected to the login page.
- Question templates are shared across courses. However, teachers can only add questions to draft assignments and draft quizzes belonging to their own course.

## Screenshots
Main State:
![alt text](S-31-QuestionBank-Desktop.png)

Empty State:
![alt text](S-31-QuestionBank-Empty.png)

Error State:
![alt text](S-31-QuestionBank-Error.png)

Mobile View:
![alt text](S-31-QuestionBank-Mobile.png)


## Elements and Action
| Element | Action | Validation |
|---|---|---|
|Dashboard Tab|Returns the teacher to the current course dashboard|Teacher must have access to the course|
|Classlist Tab|Displays the classlist for the current course|Teacher must have access to the course|
|Assignments Tab|Displays assignments for the current course|Teacher must have access to the course|
|Quizzes Tab|Displays quizzes for the current course|Teacher must have access to the course|
|Grades Tab|Displays grades for the current course|Teacher must have access to the course|
|Discussions Tab|Displays course discussions|Subject to course discussion access restrictions|
|Notifications Tab|Displays course notifications|Subject to notification access restrictions|
|Statistics Tab|Displays statistics for the current course|Teacher must own the course|
|Question Bank Tab|Opens the Question Bank for the current course|Teacher must own the course|
|Search Field|Searches question templates by subject, topic, or unit and supports minor spelling mistakes|No required input|
|Subject Filter|Filters question templates by subject|Only matching subjects are displayed|
|Topic Filter|Filters question templates by topic|Available topic options are based on the selected subject|
|Unit Filter|Filters question templates by unit|Only matching units are displayed|
|Difficulty Filter|Filters question templates by difficulty|Matches Easy, Medium, or Hard|
|Problem Type Filter|Filters question templates by question type|Matches Multiple Choice, True/False, Arithmetic, or Fill in the Blank|
|Sort Options|Organizes question templates by the selected sorting option|Unsupported sorting options default to Topic|
|Question Template|Displays information about a mathematical question template|None|
|Question Variation|Displays a saved example of the question template|A saved variation must exist|
|Correct Answer Preview|Displays the saved correct answer for a question variation|Displays Answer unavailable when the saved answer is missing or empty|
|Assignment Selection|Allows the teacher to select an existing draft assignment|Assignment must belong to the current course and have draft status|
|Add to Assignment Button|Adds the selected question template to the selected assignment|Valid assignment and template required; duplicate templates are prevented|
|Quiz Selection|Allows the teacher to select an existing draft quiz|Quiz must belong to the current course and have draft status|
|Add to Quiz Button|Adds the selected question template and its first saved variation to the selected quiz|Valid quiz and template required; a variation must exist; duplicate templates are prevented|
|Create Assignment Button|Opens the Create Assignment screen|Teacher must own the current course|

## Data
The Question Bank reads question templates, question variations, course information, and available draft assignments and quizzes.

| Table | Operation | Purpose |
|---|---|---|
|`accounts_user`|Read|Identifies the authenticated user and verifies the teacher role|
|`courses_course`|Read|Identifies the current course and verifies course ownership|
|`question_bank_questiontemplate`|Read|Retrieves question templates, subjects, units, topics, question types, difficulty levels, and associated metadata|
|`question_bank_templatevariation`|Read|Retrieves saved question variations, parameters, rendered questions, and correct answers|
|`assessments_assignment`|Read|Retrieves draft assignments belonging to the current course|
|`question_bank_assignmentquestion`|Read and Write|Checks existing question associations and connects selected question templates to assignments|
|`quizzes_quiz`|Read|Retrieves draft quizzes belonging to the current course|
|`quizzes_quizquestion`|Read and Write|Checks for duplicate questions and adds selected question templates and variations to quizzes|

Searching, filtering, sorting, and previewing questions do not modify question templates or variations.

Adding a question to an assignment creates a record in `question_bank_assignmentquestion`.

Adding a question to a quiz creates a record in `quizzes_quizquestion`.

Existing question templates and variations are not modified when they are added to an assignment or quiz.

## Navigation
Teachers arrive at the Question Bank by opening one of their courses and selecting the Question Bank tab from the course navigation bar.

From the Question Bank, teachers can navigate to:
- Course Dashboard
- Classlist
- Assignments
- Quizzes
- Grades
- Discussions
- Notifications
- Statistics
- Create Assignment

Searching, filtering, and sorting refresh the Question Bank with matching results.

## Changes since the proposal

No Changes

## Known Issues

No known issues