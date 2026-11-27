## Purpose

The Assignments page is where a course's assignments live. Teachers create, publish, unpublish, edit, and delete assignments and jump to each assignment's problems and submissions. Students see their published assignments, download the files, submit their work with an optional comment, and see their grade and teacher feedback. Everyone can search and filter the list.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/assignments/

Access: The course's teacher, students enrolled in the course, and graders assigned to the course. Anyone else is redirected to the course list.

- Teachers see every assignment, including drafts, plus all management controls.
- Students see only published and closed assignments.
- Graders see published and closed assignments in read-only form with a "View Assignment" button.

## Screenshots

### Teacher View
![Teacher View](S-13-Assignments-Teacher.png)

### Phone View (375px)
![Phone View](S-13-Assignments-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| New Assignment Button (teacher) | Opens the new assignment form. | Course teacher only. |
| New Assignment Form (teacher) | Creates an assignment with a title, description, due date, points, optional file for students, and Draft or Published status. | Title required. Points must be at least 1. Status must be Draft or Published. |
| Build from Question Bank Button (teacher) | Takes the teacher to the question bank to build an assignment from template problems. | Course teacher only. |
| Search Field | Finds assignments by name. Tolerates typos, so "homwork" still finds "Homework 1". | None |
| Status Filter | Shows only Draft, Open, or Closed assignments. Students can choose Open or Closed. | None |
| Due Date Filter | Shows assignments due this week, upcoming, past due, or with no due date. | None |
| Filter / Clear Buttons | Applies the search and filters, or clears them. | None |
| Assignment Card | Shows the title, status badge (Draft, Open, or Closed), due date, points, and description. | None |
| Download File Button | Downloads the file attached to the assignment. | Only shown when a file is attached. |
| Problems Button (teacher) | Opens S-14 Assignment Problems and shows the problem count. | Course teacher only. |
| Submissions Button (teacher) | Opens S-15 Submitted Assignments and shows how many students have submitted (for example 3/10). | Course teacher only. |
| Edit Button (teacher) | Opens S-16 Edit Assignment. | Course teacher only. |
| Publish Button (teacher) | Makes a draft visible to students and notifies them. | Draft assignments only. |
| Unpublish Button (teacher) | Moves a published assignment back to draft so students can no longer see it. | Published assignments only. |
| Delete Button and Modal (teacher) | Asks for confirmation, then permanently deletes the assignment. | Blocked if any student has submitted work. |
| Upload Your Work (student) | Lets the student choose a file and submit it. | File required. One submission per assignment. Published assignments only. |
| Comment for Your Teacher (student) | Optional comment sent with the submission. | 1,000 characters maximum. |
| Submitted Status, Grade, and Feedback (student) | Shows when the student submitted, their grade or "Not graded yet" or "Excused," their comment, and the teacher's feedback. | Shown after submitting. |
| View Assignment Button (grader) | Opens a read-only view of the assignment. | Assigned graders only. |

## Data

Tables: Reads `assessments_assignment`, `assessments_submission`, `courses_course`, `courses_enrollment`, `courses_coursegrader`, `question_bank_assignmentquestion`. Writes `assessments_assignment`, `assessments_submission`, `notifications_notification`. See [schema.md](../schema.md).

The page reads assignments for the course from the Assignment table, filtered by the user's role. For teachers it also counts each assignment's problems and submissions and the number of enrolled students. For students it reads their own Submission for each assignment.

- Creating, editing, publishing, unpublishing, and deleting update or remove Assignment records. Publishing creates a notification and email for every enrolled student.
- Submitting creates a Submission record with the uploaded file, the comment, and the submission time, and notifies the teacher and the course's graders.
- Search and filters only change what is displayed and don't change any data. Name search uses Python's difflib SequenceMatcher, with a 0.6 similarity threshold for the whole title and 0.75 for single words.

## Navigation

Users arrive at the Assignments page from the Assignments tab in the course navigation.

From the Assignments page, users can navigate to:

- S-14-Assignments Problems (teacher)
- S-15-Submitted Assignments (teacher)
- S-16-Edit Assignments (teacher)
- S-32-Question Bank - Create an Assignment (teacher)
- Grader read-only assignment view (grader)
- Other course tabs (Dashboard, Classlist, Quizzes, Grades, Notifications)

## Changes since the proposal

Edit, unpublish, and delete (TASUB-5) and search with status and due date filters (TASUB-8) were added. Deleting is blocked once students have submitted, so grades are never lost. The teacher can unpublish the assignment instead.

## Known Issues

Search matches assignment titles only, not descriptions. A student can submit only once per assignment and can't replace their file after submitting.
