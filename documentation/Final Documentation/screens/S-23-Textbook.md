## Purpose
Allows students to access the textbook associated with their course so they can review course material and study independently.

## Route and Access

http://localhost:8000/textbooks/{course_id}/

## Screenshots
Main State:
![alt text](S-23-Textbook.png)

Empty State:
- The Textbook screen does not have a dedicated empty state. Courses without an assigned textbook do not display the Textbook navigation tab. Attempting to access the Textbook screen directly returns a 404 response.

Error State:
![alt text](S-23-Textbook-Error.png)

Mobile View:
![alt text](S-23-Textbook-Mobile.png)

## Elements and Action
| Element | Action | Validation |
|---|---|---|
|Dashboard Tab|Returns the student to the current course dashboard|Student must have access to the course|
|Classlist Tab|Displays the classlist for the current course|Student must have access to the course|
|Assignments Tab|Displays assignments for the current course|Student must have access to the course|
|Quizzes Tab|Displays quizzes for the current course|Student must have access to the course|
|Textbook Tab|Opens the textbook associated with the current course|Student must be enrolled in an active course with an assigned textbook|
|Grades Tab|Displays the student's grades for the current course|Student must be enrolled in the course|
|Discussions Tab|Displays discussions for the current course|Subject to course discussion access restrictions|
|Notifications Tab|Displays notifications for the current course|Subject to notification access restrictions|
|Embedded PDF Viewer|Allows the student to read the textbook directly within Mira|Student must have textbook access and the PDF file must exist|
|Open PDF in New Tab Button|Opens the textbook PDF in a separate browser tab|Student must have textbook access and the PDF file must exist|
|Download Textbook Button|Downloads the textbook PDF to the student's device|Student must have textbook access and the PDF file must exist|

## Data
The Textbook screen reads user, course, and enrollment information to determine which textbook the student can access.

| Table | Operation | Purpose |
|---|---|---|
|`accounts_user`|Read|Identifies the authenticated user and verifies that the user has the student role|
|`courses_course`|Read|Identifies the requested course, its name, and whether the course is active|
|`courses_enrollment`|Read|Verifies that the student is enrolled in the requested course|

The textbooks are stored as PDF files in the source_textbooks/ directory. The association between each course and its textbook is defined in student_resources/views.py.

| Course | Textbook File |
|---|---|
|College Algebra|`CollegeAlgebra-OP.pdf`|
|Pre-Algebra|`prealgebra-2e_-_WEB.pdf`|
|Algebra I|`algebra-1_-_WEB.pdf`|

## Navigation
Students arrive at the Textbook screen by opening an enrolled course and selecting the Textbook tab from the course navigation bar.

From the Textbook screen, students can navigate to:
- Course Dashboard
- Classlist
- Assignments
- Quizzes
- Grades
- Discussions
- Notifications

## Changes since the proposal

No Changes

## Known Issues

No known issues