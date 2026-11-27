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

| Table name | Foreign Key  | References | Cardinality | On Delete | Reason |
|---|---|---|---|---|---|
| Course | teacher | User | One-to-Many | Protect | Delete is refused if any course still points at the teacher. |
| CourseGrader | course | Course | One-to-Many | Cascade | Removed with the course. |
| CourseGrader | grader | User | One-to-Many | Cascade | Removed with the user, since a grader can't exist without a user. |
| Enrollment | course | Course | One-to-Many | Cascade | Removed with the course, since the course no longer exists. |
| Enrollment | student | User | One-to-Many | Cascade | Removed with the student's account, because the row only says which course that person joined. |
| Assignment | course | Course | One-to-Many | Cascade | Removed with the course, because the course field is required on every assignment. |
| AssignmentQuestion | assignment | Assignment | One-to-Many | Cascade | Removed with the assignment, since the row only links a question template to the assignment. |
| AssignmentQuestion | question_template | QuestionTemplate | One-to-Many | Protect | Delete is refused if an assignment still uses the template. |
| Submission | assignment | Assignment | One-to-Many | Cascade | Removed with the assignment, because it is a submission for that assignment. |
| Submission | student | User | One-to-Many | Cascade | Removed with the student. |
| QuestionTemplate | course | Course | One-to-Many | Set Null | Only the course_id gets cleared, since templates are shared globally. |
| TemplateVariation | question_template | QuestionTemplate | One-to-Many | Cascade | Removed with the template, since a variation requires a template. |
| Quiz | course | Course | One-to-Many | Cascade | Removed with the course, since a quiz is in one course. |
| QuizQuestion | quiz | Quiz | One-to-Many | Cascade | Removed with the quiz, since a question sits in a quiz. |
| QuizQuestion | question_template | QuestionTemplate | One-to-Many | Cascade | Removed with the template, since the question comes from it. |
| QuizQuestion | template_variation | TemplateVariation | One-to-Many | Cascade | Removed with the variation. |
| QuizQuestionTiming | attempt | QuizAttempt | One-to-Many | Cascade | Removed with the attempt, since the timing needs an attempt. |
| QuizQuestionTiming | question | QuizQuestion | One-to-Many | Cascade | Removed with the question, since the timing is for that question on the quiz. |
| QuizAttempt | quiz | Quiz | One-to-Many | Protect | Delete is refused if there are attempts from students, since attempts hold the grades. |
| QuizAttempt | student | User | One-to-Many | Protect | Delete is refused if the student has any attempts, since those rows have their quiz grades. |
| Discussion | course | Course | One-to-Many | Cascade | Removed with the course, since every discussion belongs to one course. |
| Discussion | author | User | One-to-Many | Protect | Delete is refused if the user has any threads, since threads stay with the course. |
| DiscussionReply | discussion | Discussion | One-to-Many | Cascade | Removed with the discussion, since a reply has no thread without it. |
| DiscussionReply | author | User | One-to-Many | Cascade | Removed with the reply author, since the thread stays. |
| DiscussionRead | discussion | Discussion | One-to-Many | Cascade | Removed with the discussion, since it only stores if a user read it. |
| DiscussionRead | user | User | One-to-Many | Cascade | Removed with the user, since a read mark only applies to them. |
| Notification | recipient | User | One-to-Many | Cascade | Removed with the recipient, since nobody can receive it. |
| Notification | course | Course | One-to-Many | Cascade | Removed with the course, since the notification was for the course. |
| SeededUser | user | User | One-to-One | Cascade | Removed with the user, since the seed key only tracks that user. |
| SeededCourse | course | Course | One-to-One | Cascade | Removed with the course, since the seed key only tracks that course. |
| SeededQuiz | quiz | Quiz | One-to-One | Cascade | Removed with the quiz, since the seed key only tracks that quiz. |
| SeededQuestion | quiz_question | QuizQuestion | One-to-One | Cascade | Removed with the question, since the seed key only tracks that question. |
| SeededQuestionTemplate | question_template | QuestionTemplate | One-to-One | Cascade | Removed with the template, since the seed key only tracks that template. |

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

# Migrations
Below are all the migrations in the application. A total of 59.

| Order | Migration | What it changed |
|---|---|---|
| 1 | `contenttypes.0001_initial` | Creates content types and makes each app/model pair unique. |
| 2 | `contenttypes.0002_remove_content_type_name` | Removes the stored content type name and updates the content type definition. |
| 3 | `auth.0001_initial` | Creates permission and group models and defines Django's swappable user model. |
| 4 | `auth.0002_alter_permission_name_max_length` | Increases the maximum length of permission names. |
| 5 | `auth.0003_alter_user_email_max_length` | Increases the email length in Django's default user definition. |
| 6 | `auth.0004_alter_user_username_opts` | Updates the username options in Django's default user definition. |
| 7 | `auth.0005_alter_user_last_login_null` | Allows a missing last-login value in Django's default user definition. |
| 8 | `auth.0006_require_contenttypes_0002` | Requires the updated content type migration without changing columns itself. |
| 9 | `auth.0007_alter_validators_add_error_messages` | Updates username validation and error messages in Django's default user definition. |
| 10 | `auth.0008_alter_user_username_max_length` | Increases the username length in Django's default user definition. |
| 11 | `auth.0009_alter_user_last_name_max_length` | Increases the last-name length in Django's default user definition. |
| 12 | `auth.0010_alter_group_name_max_length` | Increases the maximum length of group names. |
| 13 | `auth.0011_update_proxy_permissions` | Updates permissions associated with proxy models. |
| 14 | `auth.0012_alter_user_first_name_max_length` | Increases the first-name length in Django's default user definition. |
| 15 | `accounts.0001_initial` | Creates the custom User model with teacher/student roles and inherited authentication fields. |
| 16 | `accounts.0002_alter_user_options_alter_user_managers_and_more` | Normalizes and validates existing emails, replaces username login with email login, and adds case-insensitive email uniqueness. |
| 17 | `accounts.0003_user_profile_picture` | Adds the optional profile_picture field to User. |
| 18 | `accounts.0004_alter_user_role` | Adds grader to the available user roles. |
| 19 | `admin.0001_initial` | Creates the Django admin action log and its user/content-type relationships. |
| 20 | `admin.0002_logentry_remove_auto_add` | Changes the admin action timestamp from automatic creation to a default timestamp. |
| 21 | `admin.0003_logentry_add_action_flag_choices` | Adds named choices for the type of admin action. |
| 22 | `courses.0001_initial` | Creates Course and Enrollment, including teacher ownership and unique student enrollment per course. |
| 23 | `assessments.0001_initial` | Creates Assignment with its course, description, due date, points, and publication status. |
| 24 | `assessments.0002_submission` | Creates Submission and prevents duplicate submissions for the same student and assignment. |
| 25 | `assessments.0003_submission_graded_at_submission_score` | Adds the submission score and grading timestamp. |
| 26 | `assessments.0004_submission_grading_status_submission_proposed_score_and_more` | Adds grading status and proposed scores and changes submission scores to decimal values. |
| 27 | `assessments.0005_assignment_attachment` | Adds an attachment field for assignment files. |
| 28 | `assessments.0006_submission_file` | Adds the uploaded student file field to Submission. |
| 29 | `assessments.0007_submission_comment` | Adds the student comment field to Submission. |
| 30 | `assessments.0008_submission_feedback` | Adds the feedback field to Submission. |
| 31 | `assessments.0009_assignment_answer_key` | Adds the answer-key file field to Assignment. |
| 32 | `courses.0002_course_description_course_end_date_course_semester_and_more` | Adds course description, start date, end date, and semester. |
| 33 | `courses.0002_course_course_code` | Adds the course_code field. |
| 34 | `courses.0003_merge_course_fields` | Combines the two course 0002 migration branches without adding further schema changes. |
| 35 | `courses.0004_course_banner` | Adds the optional course banner field. |
| 36 | `courses.0005_coursegrader` | Creates CourseGrader and prevents assigning the same grader to the same course twice. |
| 37 | `courses.0006_course_color` | Adds the course color field and its available choices. |
| 38 | `discussions.0001_initial` | Creates discussions, replies, and per-user read records with one read record per discussion and user. |
| 39 | `question_bank.0001_initial` | Creates QuestionTemplate and TemplateVariation with question definitions, parameters, and answers. |
| 40 | `question_bank.0002_assignmentquestion` | Creates AssignmentQuestion to link templates to assignments without duplicate selections. |
| 41 | `question_bank.0003_alter_assignmentquestion_options_and_more` | Updates model display names, assignment-question ordering, and supported problem types. |
| 42 | `quizzes.0001_initial` | Creates Quiz and QuizQuestion with their course, template, and variation relationships. |
| 43 | `quizzes.0002_quizattempt` | Creates QuizAttempt with a unique quiz/student/attempt number, grading state, scores, and timestamps. |
| 44 | `quizzes.0003_alter_quiz_options_alter_quizattempt_options_and_more` | Updates model labels, removes quiz_type, adds quiz status, and changes the older is_published field. |
| 45 | `quizzes.0004_remove_quiz_is_published` | Removes is_published so quiz publication uses status. |
| 46 | `infrastructure.0001_initial` | Creates SeededUser to associate a stable seed key with a user. |
| 47 | `infrastructure.0002_seededcourse` | Creates SeededCourse to associate a stable seed key with a course. |
| 48 | `infrastructure.0003_alter_seededcourse_options_alter_seededuser_options` | Updates the display names of the seeded user and course tracking models. |
| 49 | `infrastructure.0004_seededquestion_seededquiz` | Creates SeededQuestion and SeededQuiz to track existing demo quiz questions and quizzes. |
| 50 | `infrastructure.0005_seededquestiontemplate` | Creates SeededQuestionTemplate to track existing demo question templates. |
| 51 | `notifications.0001_initial` | Creates Notification with its recipient, optional course, message, link, read status, and creation time. |
| 52 | `question_bank.0004_alter_questiontemplate_answer_template_and_more` | Allows blank formula and answer-template JSON fields and updates the supported problem types. |
| 53 | `question_bank.0005_questiontemplate_hint_and_more` | Adds hints and source-reference information to QuestionTemplate. |
| 54 | `quizzes.0004_quizattempt_answers` | Adds the answers JSON field to QuizAttempt. |
| 55 | `quizzes.0005_merge_20261031_2235` | Combines the two quiz 0004 migration branches without adding further schema changes. |
| 56 | `quizzes.0006_quizattempt_manual_grades` | Adds the manual_grades JSON field for teacher-awarded question points. |
| 57 | `quizzes.0007_quizquestiontiming` | Creates QuizQuestionTiming with time totals, visit tracking, and one record per attempt and question. |
| 58 | `quizzes.0008_quiz_attempt_question_results` | Adds saved question results to QuizAttempt so submitted question details and grading outcomes can be preserved. |
| 59 | `sessions.0001_initial` | Creates the database session table with session keys, session data, and expiration dates. |

## Building the schema from an empty database

With Docker Desktop running, the environment configured as described in the [development guide](../development.md), and an empty PostgreSQL database, start the application from the repository root:

```powershell
docker compose up --build
```

The web container runs `python manage.py migrate --noinput` before starting Django. The same migration command can be run directly through the container:

```powershell
docker compose exec -T web python manage.py migrate
```

This applies the existing migration files and creates the schema. 


# Sensitive Data

Mira stores account information as well as student work and activity. 

| Table | Columns | Information held |
|---|---|---|
| accounts_user | `email`, `first_name`, `last_name`, `profile_picture` | Account contact information and the path to an uploaded profile picture. |
| accounts_user | `password`, `last_login`, `date_joined`, `role`, `is_active`, `is_staff`, `is_superuser` | The password hash, account activity, role, and access settings. |
| courses_course | `teacher_id` | Identifies the teacher who owns the course. |
| courses_enrollment | `student_id`, `course_id`, `enrolled_at` | Associates a student with a course and records when they were enrolled. |
| courses_coursegrader | `grader_id`, `course_id`, `assigned_at` | Associates a grader with the course assigned to them. |
| assessments_submission | `student_id`, `assignment_id`, `file`, `comment`, `feedback`, `score`, `proposed_score`, `grading_status`, `submitted_at`, `graded_at` | Student work, comments, feedback, grades, and submission/grading activity. |
| quizzes_quizattempt | `student_id`, `quiz_id`, `attempt_number`, `answers`, `question_results`, `manual_grades`, `score`, `points_possible`, `status`, `grading_status`, `started_at`, `expires_at`, `submitted_at`, `graded_at` | A student's quiz responses, results, teacher-awarded points, scores, and attempt history. |
| quizzes_quizquestiontiming | `attempt_id`, `question_id`, `seconds`, `opened_at`, `first_opened_at`, `visit_count`, `updated_at` | Time spent and visits to a question. The attempt links this activity to a student. |
| discussions_discussion | `author_id`, `title`, `description`, `attachment`, `created_at`, `updated_at` | The author and content of a discussion, including any uploaded attachment. |
| discussions_discussionreply | `author_id`, `discussion_id`, `message`, `created_at` | A user's reply and when they posted it. |
| discussions_discussionread | `user_id`, `discussion_id`, `last_read_at` | Records which discussion a user has read and when. |
| notifications_notification | `recipient_id`, `course_id`, `title`, `message`, `link`, `is_read`, `created_at` | Notifications sent to a specific user. Their content can include names, grades, and course activity. |

Uploaded content can contain additional personal information. This includes `courses_course.banner`, `assessments_assignment.attachment`, `assessments_assignment.answer_key`, `assessments_submission.file`, `discussions_discussion.attachment`, and `accounts_user.profile_picture`. The database stores the file paths, while the files themselves are stored under `MEDIA_ROOT`. 

Django's database session data is signed and encoded. No extra configurations were addded besides the ones supplied by default from Django and Postgresql.

## Password storage

Passwords are stored in `accounts_user.password` using Django's salted PBKDF2 with HMAC-SHA256 algorithm. Its Django identifier is `pbkdf2_sha256`. The project does not override `PASSWORD_HASHERS`, so it uses Django's default hasher. The Django 5.2.17 implementation checked for this document uses 1,000,000 iterations for a newly created hash.

The stored value has this format:

```text
pbkdf2_sha256$<iterations>$<salt>$<hash>
```

The account manager calls `set_password()` when creating users, including superusers. The registration and password-reset forms also use Django's password handling. Django checks a supplied password against the saved hash instead of recovering an original password from the database.

The demo password is included in the seed configuration so the generated accounts can be used for testing. It still goes through `set_password()` before being stored in the account table. No user passwords are stored as plain text or reversibly encrypted values.

# Seed Data

The seed command creates sample accounts, courses, and coursework so the team can use Mira without entering all of that information manually. It also gives the dashboards and Statistics page different results to display. The main command runs through /infrastructure/seeding/run.py 

## What the seed creates

| Data | What is created |
|---|---|
| Teachers | Two generated teachers, Kelly Obrien and Mark Bailey. Their demo emails are `kelly.obrien@example.com` and `mark.bailey@example.com`. |
| Courses | Pre-Algebra sections 101 and 102 for Kelly, plus Algebra I section 101 and Algebra II section 101 for Mark. The seeded courses are active. |
| Students and enrollments | A generated roster of 10-30 students for each section. The current config makes 10, 30, 30, and 22 students respectively, for 92 students. Names come from Faker and emails use the example.com domain. |
| Administrator | An optional superuser using `SUPERUSER_EMAIL` and `SUPERUSER_PASSWORD`. If both are unset, no admin is created. If only one is set, the command stops with an error. |
| Basic question templates | Six simple templates and their variations, covering two true/false, two multiple-choice, and two arithmetic questions. |
| College Algebra question bank | Twenty additional templates and variations, with five questions each for multiple choice, true/false, arithmetic, and fill in the blank. These include hints and textbook references. The main seed command loads this catalog automatically. |
| Premade Quiz | A published quiz with the six basic questions on the first course returned for a matching teacher. In this version, the teacher lookup matches Mark's seeded account. Kelly's email is misspelled as `kelly.obrein@example.com` in that lookup, so her normal seeded account is skipped by this particular seeder. |
| Statistics assignments | One published Statistics Demo Assignment in each of Kelly's two courses. Each assignment has 100 possible points and a due date one week ahead when no due date is already saved. Some students have finalized grades, some have ungraded submissions, and others have no submission. |
| Statistics quizzes and attempts | Addition Basics, Linear Equations and Everyday Math, and Multiplication, Functions, and Exponents in each of Kelly's two courses. Initial data includes published and closed quizzes, correct and incorrect answers, blank answers, in-progress work, students who have not started, and improved retakes.  |
| Question timings | Synthetic times for submitted attempts on the statistics demo quizzes. Times vary by student and question, with a few samples  missing so the page can show how those are excluded. |
| Seed tracking | SeededUser, SeededCourse, SeededQuiz, SeededQuestion, and SeededQuestionTemplate records associate stable keys with generated records so later runs can find them again. |

The generated teachers and students use the shared demo password `Demoing1`. 

## Running the seed

Run these commands after configuring the environment file and starting the containers:

```powershell
docker compose exec -T web python manage.py migrate 
docker compose exec -T web python manage.py seed
```

To inspect the statistics examples, sign in as `kelly.obrien@example.com` with the demo password and open Pre-Algebra section 101 or 102.

The startup script also supports automatic seeding when `SEED_ON_STARTUP=true` is set in the web container's environment. The example environment file sets it to `false`, so starting the application does not normally seed data by itself. Migrations still run automatically at startup.

## What happens when the seed is run again

The seed reuses tracked records and existing course/student relationships instead of creating another copy each time. 

- Seeded users have their generated names and emails refreshed. If their password was changed, it is reset to `Demoing1`.
- Seeded course fields are refreshed from the course configuration. Missing seeded enrollments are added again, including a seeded student who was removed from a roster.
- The basic question definitions and variations, along with the Premade Quiz settings and question links, are refreshed from their seed definitions.
- Existing statistics assignment submissions, quiz answers, attempts, scores, and recorded timings are reused. Missing demo records can be added, and an assignment without a due date is given one.
- An existing configured administrator is reused without resetting its password. Its account must already have staff and superuser privileges.

The full run is wrapped in a transaction. If a step fails, the database changes from that seed run are rolled back.
