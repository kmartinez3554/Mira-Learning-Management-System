## Purpose
Allows teachers to create draft assignments using selected question templates from the shared Question Bank without having to develop each question from scratch.

## Route and Access
Route:
- http://localhost:8000/courses/{course_id}/question-bank/create-assignment/

Access:
- Only authenticated teachers who own the requested course can access this screen.
- Students, graders, and teachers attempting to access another teacher's course receive a 404 response. Users who are not logged in are redirected to the login page.
- Teachers can select question templates from the shared Question Bank. Created assignments belong to the current course and are automatically saved as drafts.

## Screenshots
Main State:
![alt text](S-32-CreateAssignment-Desktop.png)

Empty State:
No empty state available as long as there are question templates in the question bank.

Error State:
![alt text](S-32-CreateAssignment-Error.png)

Mobile View:
![alt text](S-32-CreateAssignment-Mobile.png)

## Elements and Action
| Element | Action | Validation |
|---|---|---|
|Back to Question Bank Button|Returns the teacher to the Question Bank for the current course without submitting the form|Teacher must own the course|
|Course Name|Displays the name of the current course|Read-only|
|Title Field|Allows the teacher to enter the assignment title|Required; maximum 200 characters|
|Description Field|Allows the teacher to enter instructions or a description for the assignment|Optional text input|
|Due Date Field|Allows the teacher to select a due date and time for the assignment|Optional; must contain a valid date and time if provided|
|Points Possible Field|Allows the teacher to enter the total number of points possible for the assignment|Required; must be a whole number of at least 1; defaults to 100|
|Question Template Card|Displays information about an available question template|Read-only|
|Question Selection Checkbox|Allows the teacher to select or deselect a question template for the assignment|At least one valid question template must be selected before the assignment can be created|
|Topic Label|Displays the topic of the question template and allows the teacher to toggle its selection|Associated with the corresponding question selection checkbox|
|Subject|Displays the subject associated with the question template|Read-only|
|Unit|Displays the unit associated with the question template|Read-only|
|Difficulty|Displays the difficulty level of the question template|Read-only|
|Example Question|Displays the first saved question variation for the template|A saved variation must exist to display an example|
|Answer Preview|Displays the saved correct answer for the example question|Displayed when a saved question variation exists|
|No Example Available Message|Informs the teacher that no example question is available for the template|Displayed when the template has no saved variations|
|No Question Templates Message|Informs the teacher that no question templates are available|Displayed when the shared Question Bank contains no templates|
|Cancel Button|Returns the teacher to the Question Bank without creating an assignment|None|
|Create Draft Assignment Button|Creates a draft assignment using the entered information and selected question templates, then redirects the teacher to the Question Bank with a confirmation message|All required fields must be valid and at least one valid question template must be selected|
|Field Validation Messages|Displays errors associated with invalid assignment information|Displayed when individual form fields fail validation|
|Question Selection Error Message|Informs the teacher that at least one question template must be selected|Displayed when question selection validation fails|
|Form Validation Messages|Displays general form validation errors|Displayed when the form contains non-field validation errors|

If form validation fails, the assignment is not created. The entered assignment information and previously selected question templates are preserved so the teacher can correct the errors and resubmit the form.

New assignments are automatically saved with Draft status and are not visible to students until published by the teacher.


## Data
The Create Assignment screen reads user, course, question template, and question variation information to display available questions and allow teachers to create assignments.

| Table | Operation | Purpose |
|---|---|---|
|`accounts_user`|Read|Identifies the authenticated user and verifies the teacher role|
|`courses_course`|Read|Identifies the current course and verifies course ownership|
|`question_bank_questiontemplate`|Read|Retrieves shared question templates and validates selected question templates|
|`question_bank_templatevariation`|Read|Retrieves saved example questions and their correct answers|
|`assessments_assignment`|Write|Creates a new draft assignment using the entered assignment information|
|`question_bank_assignmentquestion`|Write|Creates associations between the new assignment and each selected question template|

When an assignment is successfully created, a new record is inserted into `assessments_assignment`. A record is also inserted into `question_bank_assignmentquestion` for each selected question template.

The assignment and its question associations are saved within a single database transaction to prevent partially created assignments.

Existing question templates and question variations are not modified.

The assignment is automatically associated with the current course and assigned Draft status. Assignment files and answer keys are not generated or uploaded through this screen.

If form validation fails, no assignment or question association records are created.

## Navigation

Teachers arrive at the Create Assignment screen by opening the Assignments tab for one of their courses and selecting the Build from question bank button.

From the Create Assignment screen, teachers can navigate to:

- Question Bank

The Back to Question Bank button and Cancel button return the teacher to Question Bank without creating an assignment.

Successfully creating a draft assignment redirects the teacher to Question Bank, where a confirmation message is displayed.

If form validation fails, the teacher remains on the Create Assignment screen.

## Changes since the proposal

No Changes

## Known Issues

The answer previews on the Create Assignment screen display answers in their stored format rather than the MathJax formatting.