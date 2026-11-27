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
|Back to Courses Button|Returns the teacher to the course list|User must be authenticated|
|Course Name|Displays the name of the currently selected course|None|
|Search Field|Searches question templates by subject, topic, or unit and supports minor spelling mistakes|Optional text input|
|Subject Dropdown|Filters question templates by subject|Options are populated from available question templates|
|Topic Dropdown|Filters question templates by topic|Available topic options are based on the submitted subject filter|
|Unit Field|Filters question templates by unit|Optional text input|
|Difficulty Dropdown|Filters question templates by difficulty|Options include Easy, Medium, Hard, and All Difficulties|
|Problem Type Dropdown|Filters question templates by problem type|Options include Multiple Choice, True/False, Arithmetic, Fill in the Blank, and All Problem Types|
|Sort By Dropdown|Sorts question templates by Topic, Subject (A-Z), Subject (Z-A), Difficulty, Unit, or Newest|Unsupported sorting options default to Topic|
|Apply Filters Button|Applies the selected search, filters, and sorting options and refreshes the Question Bank with matching templates|No fields are required|
|Reset Filters Button|Clears search and filter selections and restores the default Question Bank view|None|
|Question Template Card|Displays information and an example question for an available question template|None|
|Topic Heading|Displays the topic of the question template|None|
|Difficulty Badge|Displays the difficulty level of the question template|Displays the saved difficulty level|
|Template ID|Displays the unique database ID of the question template|Read-only|
|Subject|Displays the subject associated with the question template|Read-only|
|Unit|Displays the unit associated with the question template|Displays None if no unit is assigned|
|Problem Type|Displays the question type associated with the template|Read-only|
|Example Question|Displays the first saved question variation using mathematical formatting when available|A saved variation must exist; otherwise a missing example message is displayed|
|Multiple Choice Options|Displays formatted answer choices for the example question|Displayed when a formatted question and formatted answer choices are available|
|Correct Answer Preview|Displays the formatted correct answer when available or the saved answer as text|Displays Answer unavailable if no formatted answer exists and the saved answer is missing or empty|
|Add to Assignment Dropdown|Allows the teacher to select an existing draft assignment|Only draft assignments belonging to the current course are available; selection is required|
|Add to Assignment Button|Adds the question template to the selected draft assignment and returns the teacher to the Question Bank with a feedback message|Valid assignment and template required; assignment must belong to the current course and have draft status; duplicate templates are prevented|
|Add to Quiz Dropdown|Allows the teacher to select an existing draft quiz|Only draft quizzes belonging to the current course are available; selection is required|
|Add to Quiz Button|Adds the question template and its first saved variation to the selected draft quiz and returns the teacher to the Question Bank with a feedback message|Valid quiz and template required; quiz must belong to the current course and have draft status; a saved variation must exist; duplicate templates are prevented|
|No Example Question Message|Informs the teacher that no example question has been saved for the template|Displayed when the template has no saved variations|
|No Draft Assignments Message|Informs the teacher that no draft assignments are available|Displayed on question cards when the current course has no draft assignments|
|No Draft Quizzes Message|Informs the teacher that no draft quizzes are available|Displayed on question cards when the current course has no draft quizzes|
|No Matching Templates Message|Informs the teacher that no question templates match the search criteria|Displayed when no question templates match the selected search and filters|
|Feedback Messages|Displays success, informational, or error messages after submitting an action|Message depends on the result of the submitted action|

Mathematical equations, expressions, answer choices, and correct answers are displayed using MathJax when formatted mathematical content is available. Questions without mathematical formatting are displayed using their original saved question text.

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
- Course List
- Course Dashboard
- Classlist
- Assignments
- Quizzes
- Grades
- Discussions
- Notifications
- Statistics

Searching, filtering, sorting, and successfully adding questions to assignments or quizzes keep the teacher on the Question Bank screen.

## Changes since the proposal

No Changes

## Known Issues

No known issues