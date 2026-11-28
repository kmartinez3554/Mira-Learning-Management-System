## Purpose

The Statistics page allows a teacher to see how the class is doing and what work still needs attention. It brings together class averages, grade bands, missing assignments, and quiz results. The teacher can also see which questions students had trouble with along with how much time they spent on each question.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/statistics/

Access: Only the teacher who owns the course.

The user needs to be logged in. Students, graders, and teachers who do not own this course receive a 404 page if they try to access its statistics. Only teachers see the Statistics tab in the course navigation.

## Screenshots

### Class Overview, Assignments, and Quiz Participation

![Statistics overview showing class performance, assignment summaries, and quiz participation](s30-statistics-overview.png)

### Filtered Quiz Results and Question Timings

![A selected quiz with expanded participation, grade distribution, most-missed questions, and timing summaries](s30-quiz-results.png)

The screenshots show Pre-Algebra section 101 using the existing demo data. In the second screenshot, Linear Equations and Everyday Math is selected. Its student list and Quiz Results Stats section are opened to show the results and timings. The numbers change as students submit work and teachers grade it.

#### Statistics on a Phone

![Statistics overview and quiz participation in the Chrome DevTools phone view](s30-statistics-mobile.png)

#### Quiz Results and Timings on a Phone

![Expanded quiz results and question timings in the Chrome DevTools phone view](s30-quiz-results-mobile.png)

The question results table can be scrolled horizontally when all of its columns do not fit on the phone screen.

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Class Enrollment Count | Shows how many students are enrolled in the course. | Counts the enrollment records for that course. |
| Class Average | Shows the average of students' finalized assignment percentages along with how many students were included. | Draft assignments and students without finalized assignment grades are not included. |
| How Your Class Is Performing | Shows the mean, median, grade chart, and the number and percentage of students in each grade band. | Uses students who have an overall grade. This includes finalized assignments and each quiz's best finalized attempt. |
| Students Below 70% | Shows how many students have an assignment average below 70%. Show students opens the list of names and grades. | Uses finalized assignment grades for students currently enrolled in the course. |
| Assignments Awaiting Grading | Shows how many submissions need grading. Show assignments opens the cards, which link to the assignment's submissions page. | Includes pending submissions and submissions needing review from enrolled students. Draft assignments are excluded. |
| Incomplete Assignments from Students | Shows missing assignments along with the student and due date. Clicking an assignment takes the teacher to its submissions. | Each missing submission for a published assignment counts as one incomplete assignment. |
| Quiz Search / Selection | Allows the teacher to search quiz titles or select one quiz from the choices. | Matches title words without requiring the same capitalization. Drafts are excluded. The selected quiz needs to belong to this course and match the filters. |
| Availability | Allows the teacher to choose All, Open, or Ended quizzes. | A published quiz is Open if it has no due date or a future due date. Other visible quizzes are Ended. An invalid filter value is treated as All. |
| Filter Button | Applies the selected quiz, title search, and availability filter. | These filters affect the Quiz Statistics section. |
| Clear Link | Removes the quiz filters. | Appears when a filter is being used. |
| Quiz Title | Takes the teacher to the quiz's detail and submissions page. | Only the teacher who owns the course can access it. |
| Participation and Completion | Shows how many students submitted, are in progress, or have not started. It also shows completion percentage and submissions needing grading. | Counts students currently enrolled in the course. Counts for pending grading and grading errors also include submitted retakes. |
| Show / Hide Students | Opens or hides the list of students who have not submitted the quiz. | Appears when there are students who have not completed it. |
| Quiz Results Stats | Opens or closes the score, grade band, question result, and timing sections. | Score distributions use the first submitted attempt from each student when that attempt has a finalized grade. |
| Most-Missed Questions | Shows correct, incorrect, and blank answers along with average points. Questions with the most incorrect and blank answers appear first. | Uses saved results from first submissions. Correctness percentages are only shown when every response has an automatic correctness result. |
| Time per Question | Shows the average and median recorded time in minutes and seconds. | Uses times greater than zero from first submitted attempts by students currently enrolled in the course. |
| Course Navigation Tabs | Take the teacher back to the dashboard or another course page. | Each page checks the user's access. |

## Data

This page gets information from the course, its enrollments, assignments, submissions, quizzes, quiz attempts, saved question results, and question timings. Draft quizzes are not included in the quiz statistics.

It is important to distinguish how each average is calculated. The Class Average uses finalized assignment grades only. Overall course grades also include the best finalized attempt for each quiz, using the quiz's weight. The quiz result and timing sections use each student's first submitted attempt for that quiz. For instance, a student might improve their overall grade with a retake, but the quiz statistics still show how they did on their first submission.

The grade bands are Below 60%, 60% to under 70%, 70% to under 80%, 80% to under 90%, and 90% and above. Students without grades that qualify for a calculation are left out of that average instead of being counted as zero. If saved question results or timings are missing, the page shows how much data is available or explains that there is no data to show.

Most controls only change which information is displayed. Opening Statistics also submits and grades expired attempts that are still in progress for quizzes that are not drafts. This happens before the quiz summaries are calculated. Saved question results keep the wording, points, responses, and grading outcome from submission, so later question edits do not change that record.

## Navigation

Teachers get to this page by clicking Statistics from their course dashboard or another page in the course.

From Statistics, teachers can navigate to:

- S-10-Course Dashboard.
- S-12-Classlist, S-13-Assignments, S-17-Quizzes, S-24-Grades, S-26-Discussions, S-29-Notifications, and S-31-Question Bank through the course tabs.
- S-15-Submitted Assignments through the cards awaiting grading or the missing assignment links.
- S-18-Quiz Submissions through a quiz title.
- S-07-Home through the Courses link in the header.

## Changes since the proposal

- The early placeholders were replaced with actual assignment and quiz data, grade charts, and reusable components that also appear on the teacher dashboard.
- Added searching and selection by quiz name along with All, Open, and Ended filters.
- Added saved question results from first submissions along with average and median time per question.
- Missing assignments and assignments awaiting grading can be opened and collapsed. Their links take the teacher to the corresponding submissions page.
- The Class Average only uses assignments, while the overall course grade distribution also includes quizzes.

## Known Issues

- The original STATS-2 requirement called for the 75th, 50th, 25th, and 10th percentiles. The final page shows mean, median, and fixed grade bands, but all four of those percentiles were not implemented.

