## Purpose

The course dashboard is where a user can see information about their course and navigate to its different pages. Teachers can see how the class is doing along with assignments that need to be graded. Students can see their overall grade and assignments they still need to submit. Graders have their own dashboard with links to the classlist and the work assigned to them.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/

Access: The teacher who owns the course, students enrolled in it, and graders assigned to it.

The user needs to be logged in to access the dashboard. If they are not associated with the course, they will receive a 404 page. What appears on the dashboard depends on the user's role in that course.

## Screenshots

### Teacher Dashboard

![Teacher dashboard with expanded student, grading, and missing-assignment summaries](s10-dashboard-teacher.png)

### Student Dashboard

![Student dashboard showing the student's overall grade and pending assignment](s10-dashboard-student.png)

The screenshots show Pre-Algebra section 101 using the existing demo data. The numbers will change as students submit work and teachers grade it. The teacher's sections are expanded in the screenshot to show what is inside them. They are collapsed when the page first loads.

#### Teacher Dashboard on a Phone

![Teacher course dashboard in the Chrome DevTools iPhone SE phone view](s10-dashboard-teacher-mobile.png)

#### Student Dashboard on a Phone

![Student course dashboard in the Chrome DevTools iPhone SE phone view](s10-dashboard-student-mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Course Information | Shows the course name, section, teacher, status, and number of students on the teacher and student dashboards. | The user needs to be associated with the course. |
| Course Banner | Shows the banner that was uploaded for the course. | Only appears if the course has a banner. |
| Back to Courses Button | Takes the user back to their list of courses. | The user needs to be logged in. |
| Course Navigation Tabs | Allow the user to open Classlist, Assignments, Quizzes, Grades or Grading, Discussions, Notifications, Statistics, and Question Bank depending on their role. | Each page checks the user's access. Only teachers see Statistics and Question Bank. Teachers and students can see Discussions. |
| Notifications Widget | Shows recent notifications for the course and how many are unread. View all notifications opens the notifications page. | Teachers and students see notifications associated with their own account and course. |
| Edit Course Button | Takes the teacher to the form where they can edit the course. | Only the teacher who owns the course can edit it. |
| Class Average | Shows the average of students' finalized assignment grades along with how many students were included. | Only teachers see this section. Students without finalized assignment grades are not included in the average. |
| Students Below 70% | Shows how many students have an assignment average below 70%. Show students opens the list of names and grades. | Only teachers see this section. It uses finalized assignment grades. |
| Show / Collapse Assignments | Opens or hides the assignments awaiting grading. Clicking a submission card takes the teacher to that assignment's submissions. | Only teachers see this section. It includes pending submissions and submissions needing review from students currently enrolled in the course. |
| Show / Collapse Incomplete Assignments | Opens or hides the list of missing assignments, including the student, assignment, and due date. | Only teachers see this section. Each missing submission for a published assignment counts as one incomplete assignment. |
| Overall Course Grade | Shows the student's grade along with the points earned and possible. | Students see their own grade. It uses finalized assignment grades and their best finalized attempt for each quiz. |
| Overdue and Pending Assignments | Shows published assignments the student has not submitted. | Students see their own missing work. Assignments past the due date are Overdue. Assignments with a future due date or no due date are Pending. |
| Course Navigation Tabs | Take the user to other pages in the course. | Each page checks the user's role and access to the course. |

## Data

The dashboard gets information from the course, its teacher, enrolled students, assignments, submissions, quiz attempts, and notifications. Teachers and students share the same course information at the top, but the information below it depends on their role. Graders have a separate layout with links to the classlist and grading tasks.

One important difference is how the grades are calculated. The teacher's class average is based on finalized assignment grades for students currently enrolled in the course. The student's overall grade includes finalized assignments as well as their best finalized attempt for each quiz, using the quiz's weight. Pending, excused, and other unfinalized grades are not included in these calculations.

Opening or closing a section only changes what the user can see on the page. The dashboard itself does not change enrollment or grades. Those changes are made through the course editing, grading, and roster management pages.

## Navigation

Users get to the dashboard by selecting a course from S-07-Home or clicking the Dashboard tab from another page in that course.

From the dashboard, users can navigate to:

- S-07-Home through Back to Courses or the Courses link in the header.
- S-12-Classlist.
- S-13-Assignments.
- S-17-Quizzes.
- S-24-Grades for teachers and students, or S-25-Submissions Awaiting Grading for graders.
- S-26-Discussions for teachers and students.
- S-29-Notifications.
- S-30-Statistics and S-31-Question Bank for teachers.
- S-23-Textbook for students in supported active courses.
- The course editing form for teachers, along with assignment submissions through the teacher's summary links.

## Changes since the proposal

- The dashboard uses `/courses/{course_id}/` instead of the original `/{course_id}/` route.
- Navigation is now arranged in tabs instead of the sidebar used in the earlier layout.
- The teacher dashboard and Statistics page share reusable components for averages, missing assignments, and assignments awaiting grading. The assignment sections can be opened and collapsed.
- The teacher's class average only includes assignments. The student's overall grade also includes quizzes.
- Graders have their own dashboard. Teachers and students have live notifications, and teachers can open a form to edit the course.

## Known Issues

- The student's Pending and Overdue sections only show assignments. The student needs to go to the Quizzes tab to check quizzes they have not completed.
- The student and teacher grade average calculation have different data strategies, thus displaying different results. This should be changed to be homogenous. 