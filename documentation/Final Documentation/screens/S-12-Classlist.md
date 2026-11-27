## Purpose

The classlist shows the teacher and students in a course. The teacher can use this page to manage the roster and assign graders to the course. Students can see who their classmates are along with the teacher's contact information. They cannot see the email addresses of other students.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/classlist/

Manage Roster: http://localhost:8000/courses/{course_id}/classlist/manage-roster/

Access: The course's teacher, enrolled students, and assigned graders can view the classlist. Only the teacher who owns the course can manage its roster or assign graders.

The user needs to be logged in. If they are not associated with the course, they are redirected to their course list. Students and graders are also redirected to the course list if they try to open Manage Roster.

## Screenshots

### Teacher Classlist

![Teacher classlist showing student emails, Manage Roster, and the Course Graders section](s12-classlist-teacher.png)

### Student Classlist

![Student classlist showing classmates' names and only the teacher's email](s12-classlist-student.png)

### Manage Roster

![Teacher roster-management page with student search, Add by email, and removal buttons](s12-manage-roster.png)

### Removal Confirmation

![Confirmation explaining that removing enrollment revokes course access while preserving coursework](s12-remove-confirmation.png)

The screenshots show Pre-Algebra section 101 using the existing demo data. The removal dialog was cancelled after taking the screenshot, so no student was removed. There were no grader accounts in this demo database, which is why the teacher's page shows that no graders are available.

#### Teacher Classlist on a Phone

![Teacher Classlist with student emails in the Chrome DevTools phone view](s12-classlist-teacher-mobile.png)

#### Student Classlist on a Phone

![Student Classlist with classmates email addresses hidden in the Chrome DevTools phone view](s12-classlist-student-mobile.png)

#### Manage Roster on a Phone

![Manage Roster search and removal controls in the Chrome DevTools phone view](s12-manage-roster-mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Teacher Card | Shows the teacher's name and email address. | Available to anyone allowed to view this course's classlist. |
| Teacher Email Link | Opens the user's email application to contact the teacher. | Uses a mailto link. Mira does not send the email itself. |
| Students List | Shows the students enrolled in the course, sorted by last name and then first name. | Only students enrolled in the selected course are listed. |
| Student Email Links | Open the user's email application to contact a student. | Only the teacher and assigned graders can see student emails. They are hidden from students. |
| Manage Roster Button | Takes the teacher to the page where they can add or remove students. | Only the teacher who owns the course can use it. |
| Search Students Field | Searches for students by name or email. Typing also filters the current roster below. | Available choices are active students who are not already enrolled. Staff and superuser accounts are excluded. Up to 20 suggestions are shown. |
| Student Search Result | Adds the selected student to the course immediately. | The server checks the account and prevents duplicate enrollment. |
| Add by Email Button | Adds the student with the exact email entered in the search field. | The email needs to be valid and belong to an existing, active student who is eligible for enrollment. An error is shown if the account cannot be found or the email is invalid. |
| Remove Button | Opens a confirmation asking whether the teacher wants to remove that student. | Only the course's teacher can do this. Nothing is removed until they confirm. |
| Remove Student Button | Removes the student from the roster after the teacher confirms. | The student loses access to the course. Their submissions, quiz attempts, and grades stay in the database. |
| Cancel / Close Buttons | Close the removal confirmation. | The student stays enrolled in the course. |
| Roster Toast | Shows a message after adding or removing a student, or when there is an error. | The message explains the result, including duplicate enrollment, invalid information, or a connection problem. |
| Back to Classlist Button | Takes the teacher from Manage Roster back to the classlist. | Only the course's teacher can access Manage Roster. |
| Assigned Graders List | Shows the graders assigned to the course. | Only the teacher can see this section. |
| Select a Grader / Assign Grader | Allows the teacher to select an existing grader and assign them to the course. | The account needs to be an active grader and cannot be staff or a superuser. Graders already assigned to the course are not shown as choices. |
| Course Navigation Tabs | Take the user to other pages in the course. | Each page checks the user's role and access to the course. |

## Data

The classlist uses the course, its teacher, student enrollments, and grader assignments to show who is associated with the course. The teacher can see student emails and the controls for assigning graders. Students can see classmates' names and the teacher's contact information. Assigned graders can also see student emails.

When a teacher adds a student, an Enrollment record is created if that student is not already in the course. Removing a student only deletes their enrollment. It is important that their account, submissions, quiz attempts, and grades stay in the database even though they no longer have access to the course. Roster changes save immediately, so there is no separate Save Roster button.

Assigning a grader creates a CourseGrader record if the assignment does not already exist. Viewing the page or searching for a student does not change the roster.

## Navigation

Users get to this page by clicking the Classlist tab from a course page. Graders can also click View Class List from their dashboard.

From the classlist, users can navigate to:

- S-10-Course Dashboard and the other course tabs available to their role.
- Manage Roster for teachers, then back through Back to Classlist.
- S-07-Home through the Courses link in the header.
- Their email application through the teacher's email, or student emails if their role allows it.

## Changes since the proposal

- Added a separate Manage Roster page where the teacher can search for a student or enter their email to enroll them. Changes save immediately, and removing a student requires confirmation.
- Added grader assignments and allowed assigned graders to see student contact information.
- Removing a student takes away their course access while keeping their existing coursework in the database.

## Known Issues

- Emails are shown as links. There is no separate Copy Email button, but users can copy the address through their browser.
- The teacher can assign graders through the Course Graders section, but there is no control on this page to remove a grader assignment.
- In the teacher phone view, names and emails share the same row and can appear crowded at this width.
