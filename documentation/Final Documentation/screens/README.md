## 2a. Screen Index for Mira - 

| Screen ID | Name | Route | Who can see it | PRD IDs | Owner |
|---|---|---|---|---|---|
|S-01|Landing|http://localhost:8000/|Anyone|LAND-1-6, PUB-1, UI-6|JM|
|S-02|Login|http://localhost:8000/login|Anyone|LOG-1-6|JM|
|S-03|Account Creation|http://localhost:8000/register|Anyone|ACREATE-1-5, GUSER-1|FR|
|S-04|Forgot Password|http://localhost:8000/forgot-password|Anyone|FORGOT-1-6|RR|
|S-05|Reset Password|http://localhost:8000/reset-password/Mg/{token}|Teacher/Grader|RESET-1-4|RR|
|S-06|Mailpit|http://localhost:8025/|Users|MAIL-1-2|RR|
|S-07|Home|http://localhost:8000/courses/|Users|HOME-1-8, UI-2, DATE-1|KM|
|S-08|Course Creation|http://localhost:8000/courses/create/|Teachers|CC-1-8|FR|
|S-09|Account|http://localhost:8000/account|Users|ACC-1-8, PUB-2|RR|
|S-10|Course Dashboard|http://localhost:8000/courses/{course_id}/|Course teacher, enrolled students, assigned graders|DASH-1-8,TDASH-1-3, SDASH-1-4, UI-1, UI-3, UI-5, PUB-3|BC|
|S-11|Calendar|http://localhost:8000/calendar/|Students|DATE-1-9|KM|
|S-12|Classlist|http://localhost:8000/courses/{course_id}/classlist/|Course teacher, enrolled students, assigned graders|CLASS-1-3, TCLASS-1-4, SCLASS-1-2, GUSER-7|BC|
|S-13|Assignments|http://localhost:8000/courses/{course_id}/assignments/|Users|TASUB-1,3,4,5,8, SASUB-1-5, GUSER-8|RR|
|S-14|Assignments Problems|http://localhost:8000/courses/{course_id}/assignments/{assignment_#}/problems|Teachers|TASUB-2|RR|
|S-15|Submitted Assignments|http://localhost:8000/courses/{course_id}/assignments/{assignment_#}/submissions/|Teachers|TASUB-6-7|RR|
|S-16|Edit Assignments|http://localhost:8000/courses/{course_id}/assignments/{assignment_#}/edit/|Teachers|TASUB-5|RR|
|S-17|Quizzes|http://localhost:8000/courses/{course_id}/quizzes/|Users|SQUIZ-1–2, SQUIZ-7, TQUIZ-1-3,TQUIZ-6–7, TSQUIZ-5, QAUTO-1|HS|
|S-18|Quiz Submissions|http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/|Teachers|TQUIZ-4, TQUIZ-10|HS|
|S-19|Edit Quizzes|http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/edit/|Teachers|TQUIZ-5, QB-3|HS|
|S-20|View Quiz before taking|http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/take/|Students|SQUIZ-2, TQUIZ-9|HS|
|S-21|Quiz Taking|http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/take/q/{question_#}|Students|SQUIZ-3–4, TQUIZ-9, TSQUIZ-1–4|HS|
|S-22|Submit Quiz|http://localhost:8000/courses/{course_id}/quizzes/{quiz_#}/take/?submitted=1|Students|SQUIZ-5–6, TQUIZ-8, QAUTO-2–3, QB-4|HS|
|S-23|Textbook|http://localhost:8000/textbooks/{course_id}/|Students|HELP-1-2|LB|
|S-24|Grades|http://localhost:8000/courses/{course_id}/grades|Teachers/Students|GRADE-1-2, SGRADE-1-4, TGRADE-1-3, UI-4|FR|
|S-25|Submissions Awaiting Grading|http://localhost:8000/courses/{course_id}/grading/|Grader|GUSER-2–6, GUSER-9|KM|
|S-26|Discussions|http://localhost:8000/discussions/{course_id}/|Teachers/Students|DISCUSS-1,4,5,6|FR|
|S-27|Create Discussions|http://localhost:8000/discussions/{course_id}/new/|Teachers|DISCUSS-2|FR|
|S-28|View Discussion|http://localhost:8000/discussions/{course_id}/{discussion_#}/|Teachers/Students|DISCUSS-1,3,4,5,6|FR|
|S-29|Notifications|http://localhost:8000/notifications/{course_id}/|Users|NOTIF-1-9|RR|
|S-30|Statistics|http://localhost:8000/courses/{course_id}/statistics/|Course teacher|STATS-1-9|BC|
|S-31|Question Bank|http://localhost:8000/courses/{course_id}/question-bank/|Teachers|QB-1-6|LB|
|S-32|Question Bank - Create an Assignment|http://localhost:8000/courses/{course_id}/question-bank/create-assignment/|Teachers|QB-3, TASUB-1-3|LB|



