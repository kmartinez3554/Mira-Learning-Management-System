# ERD Diagram

The png file labeled as 'PRC DATA MODEL-ore-v1.png' is the first iteration of the database tables some table names have been changed or not been implemented at all yet.

# Database Tables

| Table name | Primary Key  | Purpose | 
|---|---|---|
| accounts_user | id | Each user is categorized as either teacher or student with an email and password associated with that user. As well as first/last name, if the user is a superuser, are they an active user, date the user joined, and a profile picture associated with the user. |
| courses_course | id | Allow teacher to be able to created a course with a name, course_code, description, start/end date, if the course is active or not. Once course is created teacher is automatically assigned to. |
| courses_enrollment | id | Allow a student to be enrolled into a course. |
| assessments_assignment | id | Allow a teacher to add a assignment into courses with a description, title, due date, points, status, when it was created, and if any updates were made to the assignment. |
| assessments_submission | id | Allow a student to submit an assignment along with date/time of submission, score of the assignment, grade, and grading status of the assignment. |
| question_bank_questiontemplate | id | A template for teachers to use to be able to choose a subject, unit, or topic that outlines the formula, answer, difficulty and time created. |
| question_bank_templatevariation | id | Be able to change the parameters of the question_bank_questiontemplate. |
| quizzes_quiz | id | Allow a teacher to create a quiz, along with the title, description, type of quiz, due date, weight of the quiz, attempts allowed for student, and date created and published. |
| quizzes_quizquestion | id | Allow for when student is completing quiz, to see the question, answer it, points possible for that question, and the positioning. |
| quizzes_quizattempt | id | Show the student how many attempts they have left for a quiz, along with status, grading status, starting time, due date, if submitted, and what the grade is / points possible for grade. |

# Foreign Keys , Relationships , & Cardinality

| Table name | Foreign Key  | References | Cardinality |
|---|---|---|---|
| Course | teacher | User | One-to-Many |
| Enrollment | course | Course | One-to-Many |
| Enrollment | student | User | One-to-Many |
| Assignment | course | Course | One-to-Many |
| Submission |assignment |Assignment | One-to-Many |
| Submission | student | User | One-to-Many |
| QuestionTemplate | course | Course | One-to-Many |
| TemplateVariation | question_template | QuestionTemplate | One-to-Many |
| Quiz | course | Course | One-to-Many |
| QuizQuestion | quiz | Quiz | One-to-Many |
| QuizQuestion | question_template | QuestionTemplate | One-to-Many |
| QuizQuestion | template_variation | TemplateVariation | One-to-Many |
| QuizAttempt | quiz | Quiz | One-to-Many |
| QuizAttempt | student | User | One-to-Many |

# Model Mapping

| Model Class | Database Table It Maps To | Association |
|---|---|---|
| User | accounts_user | Course, Enrollment, CourseGrader, Submission, QuizAttempt, Discussion, DiscussionReply, DiscussionRead, Notification, SeededUser |
| Course | courses_course | teacher to user |
| Enrollment | courses_enrollment | course to Course, student to User |
| CourseGRader | courses_coursegrader | course to Course, grader to User |
| Assignment | assessments_assignment | course to Course |
| Submission | assessments_submission | assignment to Assignment, student to User |
| Quiz | quizzes_quiz | course to Course |
| Quiz Question | quizzes_quizquestion | quiz to Quiz, question_template to Questiontemplate, template_variation to TemplateVariation |
| QuizAttempt | quizzes_quizattempt | quiz to Quiz, student to User |
| QuizQuestionTiming | quizzes_quizquestiontiming | attempt to QuizzAttempt, question to QuizQuestion |
| QuestionTemplate | question_bank_questiontemplate | course to Course |
| TemplateVariation | question_bank_templatevariation | question_template to QuestionTemplate |
| AssignmentQuestion | question_bank_assignmentquestion | assignment to Assignment, question_template to QuestionTemplate |
| Discussion | discussions_discussion | course to Course, author to User |
| DiscussionReply | discussions_discussionreply | discussion to Discussion, author to User |
| DiscussionRead | discussions_discussion_read | discussion to Discussion. user to User |
| Notification | notifications_notification | recipient to User |
| SeededUser | infrastructure_seededuser | user to User |
| SeededCourse | infrastructure_seededcourse | course to Course |
| SeededQuiz | infrastructure_seededquiz | quiz to Quiz |
| SeededQuestion | infrastructure_seededquestion | quiz_question to QuizQuestion |
| SeededTemplateQuestion | infrastructure_seededquestiontemplate | question_template to QueastionTemplate |


# Changes From Original 

| Original ERD | Actual implementation |
|---|---|
| COURSE_TEACHER | No separate model; Course has a teacher as foreign key |
| STUDENT_ANSWER | Not implemented |
| NOTIFICATION | Not implemented; Will be present for next version of Mira |
| QUESTION | Implemented as QuizQuestion |
| TEMPLATE | Implemented as QuestionTemplate |
| QUIZ_ATTEMPT | Implemented as a field in quizzes.quiz creation but missing from the original ERD |
| ENROLLMENT | Uses an id primary key instead of the original key |

# Faked or Stubbed 

A pending feature known as the auto-grader will have a Mockup created

Two features that will not be implemented that were outlined is NOTIFICATIONS and STUDENT_ANSWER, but will be present for next version.

The original and current version are not the same with some features not implemented, and others not exactly mapped out to the original 


