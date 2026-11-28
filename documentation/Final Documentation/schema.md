# ERD Diagram

![alt text](image.png) screenshot of ERD Diagram 

// Mira — Final Project Database Schema

// Django 5.2 / PostgreSQL 18.6 | public schema
// 31 tables | 189 columns | 31 PKs | 42 FKs

//KEY:
// PK = primary key
// FK = foreign key
// UQ = single-column unique 
// NN = NOT NULL 
// NULL = nullable

// RELATIONSHIPS:
// Crow's foot: double bar = 1
// circle + bar = 0..1
// circle + crow's foot = 0..many

// COLOR CODING: (Only works on paid version)
// Blue - Accounts
// Green - Courses
// Yellow - Assessments
// Purple - Question Bank
// Orange - Quizzes
// Teal - Discussions and Notifications
// Gray - Django - Authentication and Infrastructure

// USER ROLES:
// User roles are teacher, student and grader in accounts_user

Project Mira {
  database_type: 'PostgreSQL'
  Note: '''
  Mira — Final Project Database Schema
  Django 5.2 / PostgreSQL 18.6
  31 tables | 189 columns | 31 PKs | 42 FKs
  '''
}

// Accounts
Table public.accounts_user [headercolor: #2563EB] {
  id bigint [pk, not null, increment]
  password varchar(128) [not null]
  last_login timestamptz [null]
  is_superuser boolean [not null]
  first_name varchar(150) [not null]
  last_name varchar(150) [not null]
  email varchar(254) [not null, unique]
  is_staff boolean [not null]
  is_active boolean [not null]
  date_joined timestamptz [not null]
  role varchar(10) [not null]
  profile_picture varchar(100) [not null]

  indexes {
    `lower((email)::text)` [unique, name: 'accounts_unique_email']
  }

  Note: '''
  Roles: teacher, student, grader. Unique expression index: LOWER(email) (accounts_unique_email).
  '''
}

// Courses
Table public.courses_course [headercolor: #16A34A] {
  id bigint [pk, not null, increment]
  name varchar(120) [not null]
  section varchar(50) [not null]
  is_active boolean [not null]
  created_at timestamptz [not null]
  updated_at timestamptz [not null]
  teacher_id bigint [not null] // FK
  description text [not null]
  end_date date [null]
  semester varchar(10) [not null]
  start_date date [null]
  course_code varchar [not null]
  banner varchar(100) [null]
  color varchar(20) [not null]
}

Table public.courses_coursegrader [headercolor: #16A34A] {
  id bigint [pk, not null, increment]
  assigned_at timestamptz [not null]
  course_id bigint [not null] // FK
  grader_id bigint [not null] // FK

  indexes {
    (course_id, grader_id) [unique, name: 'unique_course_grader']
  }

  Note: '''
  UNIQUE (course_id, grader_id)
  '''
}

Table public.courses_enrollment [headercolor: #16A34A] {
  id bigint [pk, not null, increment]
  enrolled_at timestamptz [not null]
  course_id bigint [not null] // FK
  student_id bigint [not null] // FK

  indexes {
    (course_id, student_id) [unique, name: 'courses_unique_student_enrollment']
  }

  Note: '''
  UNIQUE (course_id, student_id)
  '''
}

// Assessments
Table public.assessments_assignment [headercolor: #EAB308] {
  id bigint [pk, not null, increment]
  title varchar(200) [not null]
  description text [not null]
  due_at timestamptz [null]
  points_possible integer [not null]
  status varchar(10) [not null]
  created_at timestamptz [not null]
  updated_at timestamptz [not null]
  course_id bigint [not null] // FK
  attachment varchar(100) [not null]
  answer_key varchar(100) [not null]

  checks {
    `(points_possible >= 0)` [name: 'assessments_assignment_points_possible_check']
  }

  Note: '''
  CHECK (points_possible >= 0)
  '''
}

Table public.assessments_submission [headercolor: #EAB308] {
  id bigint [pk, not null, increment]
  submitted_at timestamptz [not null]
  assignment_id bigint [not null] // FK
  student_id bigint [not null] // FK
  graded_at timestamptz [null]
  score numeric(7,2) [null]
  grading_status varchar [not null]
  proposed_score numeric(7,2) [null]
  file varchar(100) [not null]
  comment text [not null]
  feedback text [not null]

  indexes {
    (assignment_id, student_id) [unique, name: 'unique_assignment_student_submission']
  }

  Note: '''
  UNIQUE (assignment_id, student_id)
  '''
}

// Question Bank
Table public.question_bank_assignmentquestion [headercolor: #9333EA] {
  id bigint [pk, not null, increment]
  added_at timestamptz [not null]
  assignment_id bigint [not null] // FK
  question_template_id bigint [not null] // FK

  indexes {
    (assignment_id, question_template_id) [unique, name: 'unique_assignment_question_template']
  }

  Note: '''
  UNIQUE (assignment_id, question_template_id)
  '''
}

Table public.question_bank_questiontemplate [headercolor: #9333EA] {
  id bigint [pk, not null, increment]
  problem_type varchar(20) [not null]
  subject varchar(100) [not null]
  unit varchar(100) [not null]
  topic varchar(100) [not null]
  formula jsonb [not null]
  answer_template jsonb [not null]
  difficulty varchar(10) [not null]
  created_at timestamptz [not null]
  course_id bigint [null] // FK
  hint text [not null]
  source_reference jsonb [not null]
}

Table public.question_bank_templatevariation [headercolor: #9333EA] {
  id bigint [pk, not null, increment]
  parameters jsonb [not null]
  correct_answer jsonb [not null]
  rendered_question text [not null]
  question_template_id bigint [not null] // FK
}

// Quizzes
Table public.quizzes_quiz [headercolor: #EA580C] {
  id bigint [pk, not null, increment]
  title varchar(200) [not null]
  description text [not null]
  due_at timestamptz [null]
  weight integer [not null]
  attempts_allowed integer [null]
  created_at timestamptz [not null]
  course_id bigint [not null] // FK
  status varchar(10) [not null]

  checks {
    `(attempts_allowed >= 0)` [name: 'quizzes_quiz_attempts_allowed_check']
    `(weight >= 0)` [name: 'quizzes_quiz_weight_check']
  }

  Note: '''
  CHECK (attempts_allowed >= 0)
  CHECK (weight >= 0)
  '''
}

Table public.quizzes_quizattempt [headercolor: #EA580C] {
  id bigint [pk, not null, increment]
  attempt_number integer [not null]
  status varchar(12) [not null]
  grading_status varchar(12) [not null]
  started_at timestamptz [not null]
  expires_at timestamptz [null]
  submitted_at timestamptz [null]
  graded_at timestamptz [null]
  score numeric(7,2) [null]
  points_possible numeric(7,2) [not null]
  quiz_id bigint [not null] // FK
  student_id bigint [not null] // FK
  answers jsonb [not null]
  manual_grades jsonb [not null]
  question_results jsonb [null]

  indexes {
    (quiz_id, student_id, attempt_number) [unique, name: 'unique_student_quiz_attempt_number']
  }

  checks {
    `(attempt_number >= 0)` [name: 'quizzes_quizattempt_attempt_number_check']
  }

  Note: '''
  Answers, question results and manual grades are JSONB columns, not separate tables.
  CHECK (attempt_number >= 0)
  UNIQUE (quiz_id, student_id, attempt_number)
  '''
}

Table public.quizzes_quizquestion [headercolor: #EA580C] {
  id bigint [pk, not null, increment]
  points_possible integer [not null]
  position integer [not null]
  question_template_id bigint [not null] // FK
  quiz_id bigint [not null] // FK
  template_variation_id bigint [not null] // FK

  checks {
    `(points_possible >= 0)` [name: 'quizzes_quizquestion_points_possible_check']
    `("position" >= 0)` [name: 'quizzes_quizquestion_position_check']
  }

  Note: '''
  CHECK (points_possible >= 0)
  CHECK ("position" >= 0)
  '''
}

Table public.quizzes_quizquestiontiming [headercolor: #EA580C] {
  id bigint [pk, not null, increment]
  seconds integer [not null]
  opened_at timestamptz [null]
  first_opened_at timestamptz [null]
  visit_count integer [not null]
  updated_at timestamptz [not null]
  attempt_id bigint [not null] // FK
  question_id bigint [not null] // FK

  indexes {
    (attempt_id, question_id) [unique, name: 'unique_attempt_question_timing']
  }

  checks {
    `(seconds >= 0)` [name: 'quizzes_quizquestiontiming_seconds_check']
    `(visit_count >= 0)` [name: 'quizzes_quizquestiontiming_visit_count_check']
  }

  Note: '''
  CHECK (seconds >= 0)
  CHECK (visit_count >= 0)
  UNIQUE (attempt_id, question_id)
  '''
}

// Discussions
Table public.discussions_discussion [headercolor: #0D9488] {
  id bigint [pk, not null, increment]
  title varchar(200) [not null]
  description text [not null]
  attachment varchar(100) [not null]
  status varchar(10) [not null]
  created_at timestamptz [not null]
  updated_at timestamptz [not null]
  author_id bigint [not null] // FK
  course_id bigint [not null] // FK
}

Table public.discussions_discussionread [headercolor: #0D9488] {
  id bigint [pk, not null, increment]
  last_read_at timestamptz [not null]
  discussion_id bigint [not null] // FK
  user_id bigint [not null] // FK

  indexes {
    (discussion_id, user_id) [unique, name: 'unique_discussion_read']
  }

  Note: '''
  UNIQUE (discussion_id, user_id)
  '''
}

Table public.discussions_discussionreply [headercolor: #0D9488] {
  id bigint [pk, not null, increment]
  message text [not null]
  created_at timestamptz [not null]
  author_id bigint [not null] // FK
  discussion_id bigint [not null] // FK
}

// Notifications
Table public.notifications_notification [headercolor: #0D9488] {
  id bigint [pk, not null, increment]
  title varchar(200) [not null]
  message text [not null]
  link varchar(500) [not null]
  is_read boolean [not null]
  created_at timestamptz [not null]
  course_id bigint [null] // FK
  recipient_id bigint [not null] // FK
}

// Django
Table public.django_admin_log [headercolor: #6B7280] {
  id integer [pk, not null, increment]
  action_time timestamptz [not null]
  object_id text [null]
  object_repr varchar(200) [not null]
  action_flag smallint [not null]
  change_message text [not null]
  content_type_id integer [null] // FK
  user_id bigint [not null] // FK

  checks {
    `(action_flag >= 0)` [name: 'django_admin_log_action_flag_check']
  }

  Note: '''
  CHECK (action_flag >= 0)
  '''
}

Table public.django_content_type [headercolor: #6B7280] {
  id integer [pk, not null, increment]
  app_label varchar(100) [not null]
  model varchar(100) [not null]

  indexes {
    (app_label, model) [unique, name: 'django_content_type_app_label_model_76bd3d3b_uniq']
  }

  Note: '''
  UNIQUE (app_label, model)
  '''
}

Table public.django_migrations [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  app varchar(255) [not null]
  name varchar(255) [not null]
  applied timestamptz [not null]

  Note: '''
  No declared foreign key relationships.
  '''
}

Table public.django_session [headercolor: #6B7280] {
  session_key varchar(40) [pk, not null]
  session_data text [not null]
  expire_date timestamptz [not null]

  Note: '''
  No declared foreign key relationships.
  '''
}

// Authentication
Table public.accounts_user_groups [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  user_id bigint [not null] // FK
  group_id integer [not null] // FK

  indexes {
    (user_id, group_id) [unique, name: 'accounts_user_groups_user_id_group_id_59c0b32f_uniq']
  }

  Note: '''
  UNIQUE (user_id, group_id)
  '''
}

Table public.accounts_user_user_permissions [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  user_id bigint [not null] // FK
  permission_id integer [not null] // FK

  indexes {
    (user_id, permission_id) [unique, name: 'accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq']
  }

  Note: '''
  UNIQUE (user_id, permission_id)
  '''
}

Table public.auth_group [headercolor: #6B7280] {
  id integer [pk, not null, increment]
  name varchar(150) [not null, unique]
}

Table public.auth_group_permissions [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  group_id integer [not null] // FK
  permission_id integer [not null] // FK

  indexes {
    (group_id, permission_id) [unique, name: 'auth_group_permissions_group_id_permission_id_0cd325b0_uniq']
  }

  Note: '''
  UNIQUE (group_id, permission_id)
  '''
}

Table public.auth_permission [headercolor: #6B7280] {
  id integer [pk, not null, increment]
  name varchar(255) [not null]
  content_type_id integer [not null] // FK
  codename varchar(100) [not null]

  indexes {
    (content_type_id, codename) [unique, name: 'auth_permission_content_type_id_codename_01ab375a_uniq']
  }

  Note: '''
  UNIQUE (content_type_id, codename)
  '''
}

// Infrastructure
Table public.infrastructure_seededcourse [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  key varchar [not null, unique]
  course_id bigint [not null, unique] // FK
}

Table public.infrastructure_seededquestion [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  key varchar [not null, unique]
  quiz_question_id bigint [not null, unique] // FK
}

Table public.infrastructure_seededquestiontemplate [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  key varchar [not null, unique]
  question_template_id bigint [not null, unique] // FK
}

Table public.infrastructure_seededquiz [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  key varchar [not null, unique]
  quiz_id bigint [not null, unique] // FK
}

Table public.infrastructure_seededuser [headercolor: #6B7280] {
  id bigint [pk, not null, increment]
  key varchar [not null, unique]
  user_id bigint [not null, unique] // FK
}

// FOREIGN KEY RELATIONSHIPS (parent PK on left, child FK on right).
// <? = one parent per child, zero or many children per parent.
// ?<? = zero or one parent per child, zero or many children per parent.
// -? = one parent per child, zero or one child per parent.

Ref accounts_user_groups_group_id_bd11a704_fk_auth_group_id: public.auth_group.id <? public.accounts_user_groups.group_id
Ref accounts_user_groups_user_id_52b62117_fk_accounts_user_id: public.accounts_user.id <? public.accounts_user_groups.user_id
Ref accounts_user_user_p_permission_id_113bb443_fk_auth_perm: public.auth_permission.id <? public.accounts_user_user_permissions.permission_id
Ref accounts_user_user_p_user_id_e4f0a161_fk_accounts_: public.accounts_user.id <? public.accounts_user_user_permissions.user_id
Ref assessments_assignment_course_id_5e9eb9a8_fk_courses_course_id: public.courses_course.id <? public.assessments_assignment.course_id
Ref assessments_submissi_assignment_id_c0fa8e47_fk_assessmen: public.assessments_assignment.id <? public.assessments_submission.assignment_id
Ref assessments_submission_student_id_e3b1a590_fk_accounts_user_id: public.accounts_user.id <? public.assessments_submission.student_id
Ref auth_group_permissio_permission_id_84c5c92e_fk_auth_perm: public.auth_permission.id <? public.auth_group_permissions.permission_id
Ref auth_group_permissions_group_id_b120cbf9_fk_auth_group_id: public.auth_group.id <? public.auth_group_permissions.group_id
Ref auth_permission_content_type_id_2f476e4b_fk_django_co: public.django_content_type.id <? public.auth_permission.content_type_id
Ref courses_course_teacher_id_846fa526_fk_accounts_user_id: public.accounts_user.id <? public.courses_course.teacher_id
Ref courses_coursegrader_course_id_e0180a13_fk_courses_course_id: public.courses_course.id <? public.courses_coursegrader.course_id
Ref courses_coursegrader_grader_id_828a9b58_fk_accounts_user_id: public.accounts_user.id <? public.courses_coursegrader.grader_id
Ref courses_enrollment_course_id_2631503e_fk_courses_course_id: public.courses_course.id <? public.courses_enrollment.course_id
Ref courses_enrollment_student_id_aebf8536_fk_accounts_user_id: public.accounts_user.id <? public.courses_enrollment.student_id
Ref discussions_discussi_author_id_40de2a8d_fk_accounts_: public.accounts_user.id <? public.discussions_discussionreply.author_id
Ref discussions_discussi_discussion_id_0516d163_fk_discussio: public.discussions_discussion.id <? public.discussions_discussionread.discussion_id
Ref discussions_discussi_discussion_id_9474eacc_fk_discussio: public.discussions_discussion.id <? public.discussions_discussionreply.discussion_id
Ref discussions_discussion_author_id_38f3ab52_fk_accounts_user_id: public.accounts_user.id <? public.discussions_discussion.author_id
Ref discussions_discussion_course_id_f2a11939_fk_courses_course_id: public.courses_course.id <? public.discussions_discussion.course_id
Ref discussions_discussionread_user_id_ed2192d5_fk_accounts_user_id: public.accounts_user.id <? public.discussions_discussionread.user_id
Ref django_admin_log_content_type_id_c4bce8eb_fk_django_co: public.django_content_type.id ?<? public.django_admin_log.content_type_id
Ref django_admin_log_user_id_c564eba6_fk_accounts_user_id: public.accounts_user.id <? public.django_admin_log.user_id
Ref infrastructure_seede_course_id_50b7b9a2_fk_courses_c: public.courses_course.id -? public.infrastructure_seededcourse.course_id
Ref infrastructure_seede_question_template_id_4cb87e6d_fk_question_: public.question_bank_questiontemplate.id -? public.infrastructure_seededquestiontemplate.question_template_id
Ref infrastructure_seede_quiz_question_id_c59ddf40_fk_quizzes_q: public.quizzes_quizquestion.id -? public.infrastructure_seededquestion.quiz_question_id
Ref infrastructure_seededquiz_quiz_id_2d89371d_fk_quizzes_quiz_id: public.quizzes_quiz.id -? public.infrastructure_seededquiz.quiz_id
Ref infrastructure_seededuser_user_id_a52508f6_fk_accounts_user_id: public.accounts_user.id -? public.infrastructure_seededuser.user_id
Ref notifications_notifi_course_id_2a871310_fk_courses_c: public.courses_course.id ?<? public.notifications_notification.course_id
Ref notifications_notifi_recipient_id_d055f3f0_fk_accounts_: public.accounts_user.id <? public.notifications_notification.recipient_id
Ref question_bank_assign_assignment_id_6517b2e8_fk_assessmen: public.assessments_assignment.id <? public.question_bank_assignmentquestion.assignment_id
Ref question_bank_assign_question_template_id_a8cd3cde_fk_question_: public.question_bank_questiontemplate.id <? public.question_bank_assignmentquestion.question_template_id
Ref question_bank_questi_course_id_a9112a69_fk_courses_c: public.courses_course.id ?<? public.question_bank_questiontemplate.course_id
Ref question_bank_templa_question_template_id_326679a0_fk_question_: public.question_bank_questiontemplate.id <? public.question_bank_templatevariation.question_template_id
Ref quizzes_quiz_course_id_6476d9c4_fk_courses_course_id: public.courses_course.id <? public.quizzes_quiz.course_id
Ref quizzes_quizattempt_quiz_id_da54d53d_fk_quizzes_quiz_id: public.quizzes_quiz.id <? public.quizzes_quizattempt.quiz_id
Ref quizzes_quizattempt_student_id_d3bbb5b6_fk_accounts_user_id: public.accounts_user.id <? public.quizzes_quizattempt.student_id
Ref quizzes_quizquestion_attempt_id_69787c3e_fk_quizzes_q: public.quizzes_quizattempt.id <? public.quizzes_quizquestiontiming.attempt_id
Ref quizzes_quizquestion_question_id_647e3039_fk_quizzes_q: public.quizzes_quizquestion.id <? public.quizzes_quizquestiontiming.question_id
Ref quizzes_quizquestion_question_template_id_b7d582c7_fk_question_: public.question_bank_questiontemplate.id <? public.quizzes_quizquestion.question_template_id
Ref quizzes_quizquestion_quiz_id_a4c4f532_fk_quizzes_quiz_id: public.quizzes_quiz.id <? public.quizzes_quizquestion.quiz_id
Ref quizzes_quizquestion_template_variation_i_823aea12_fk_question_: public.question_bank_templatevariation.id <? public.quizzes_quizquestion.template_variation_id

# Database Dictionary

### accounts_user
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|   id   |bigint|  No  | Identity| Primary Key | Unique user id|
|password|varchar(128)|No|None|-|Users password hash|
|last_login|timestamptz|Yes|None|-|Time of last login|
|is_superuser|boolean|No|None|-|If user is a superuser|
|first_name|varchar(150)|No|None|-|User's first name|
|last_name| varchar(150)|No|None|-|User's last name|
|email|varchar(254)|No|None| UNIQUE| Email used for authentication|
|is_staff|boolean|No|None|-|Whether user has staff access|
|is_active|boolean|No|None|-|Whether the account is active|
|date_joined|timestamptz|No|None|-|Date and time account was created|
|role|varchar(10)|No|None|-|User's role in Mira|
|profile_picture|varchar(100)|No|None|-|Path to user's profile picture|

#### Indexes -
- accounts_user_pkey - Unique lookup of users by ID.
- accounts_unique_email - Prevents duplicate emails
- accounts_user_email_b2644a56_like - Allow lookup by email searches
- accounts_user_email_b2644a56_uniq - Enforce unique emails

### accounts_user_groups
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key| Unique ID|
|user_id|bigint|No|None|Foreign Key to accounts_user.id|Associated user|
|group_id|integer|No|None|Foreign key to auth_group.id|Associated permission group|

#### Indexes -

- accounts_user_groups_pkey - Unique lookup by id.
- accounts_user_groups_group_id_bd11a704 - Allow lookup of users belonging to a group.
- accounts_user_groups_user_id_52b62117 - Allow lookup of groups belonging to a user.
- accounts_user_groups_user_id_group_id_59c0b32f_uniq - Prevent user joining same group twice.

### accounts_user_user_permissions
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key|Unique ID|
|user_id|bigint|No|None|Foreign key to accounts_user.id|Associated user|
|permission_id|integer|No|None|Foreign key to auth_permission.id|Permmissions given to user|

#### Indexes -

- accounts_user_user_permissions_pkey - Unique lookup by id.
- accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq - Prevent duplicate permissions for user.
- accounts_user_user_permissions_permission_id_113bb443 - Allow lookup by permission ID.
- accounts_user_user_permissions_user_id_e4f0a161 - Allow lookup of user's permissions.

### assessments_assignment
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key| Unique ID|
|title|varchar(200)|No|None|-|Assignment Title|
|description|text|No|None|-|Assignment description|
|due_at|timestamptz|Yes|None|-|Assignment deadline|
|points_possible|Integer|No|None|CHECK (points_possible >= 0)|Max points possible|
|status|varchar(10)|No|None|-|Assignment status|
|created_at|timestamptz|No|None|-|Date and time assignment was created|
|updated_at|timestamptz|No|None|-|Date and time assignment was last updated|
|course_id|bigint|No|None|Foreign key courses_course.id|Course the assignments belongs to|
|attachment|varchar(100)|No|None|-|Assignment attachment|
|answer_key|varchar(100)|No|None|-|Assignment answer key|

#### Indexes -

- assessments_assignment_pkey - Unique lookup by id.
- assessments_assignment_course_id_5e9eb9a8 - Maps assignment to a course.

### assessments_submission
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unique ID|
|submitted_at|timestamptz|No|None|-|Date and time assignment was submitted|
|assignment_id|bigint|No|None|Foreign key to assessments_assignment.id|Associated assignment|
|student_id|bigint|No|None|Foreign key to accounts_user.id|Student who submmited assignment|
|graded_at|timestamptz|Yes|None|-|Date and time assignment was graded|
|score|numeric(7,2)|Yes|None|-|Score for assignment|
|grading_status|varchar|No|None|-|Status of grade for assignment|
|proposed_score|numeric(7,2)|Yes|None|-|Proposed scole before final grading for assignment|
|file|varchar(100)|No|None|-|Path to assignment thats submitted|
|comment|text|No|None|-|Comments made with submission|
|feedback|text|No|None|-|Feedback given on assignment|

#### Indexes -

- assessments_submission_pkey - Unique lookup by id.
- assessments_submission_assignment_id_c0fa8e47 - Lookup of submissions for an assignment.
- assessments_submission_student_id_e3b1a590 - Show students submissions for an assignment.
- unique_assignment_student_submission - Prevent duplicate submissions for an assignment.

### auth_group
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|integer|No|Identity|Primary Key|Unique ID|
|name|varchar(150)|No|None|UNIQUE|Name of group|

#### Indexes -

- auth_group_pkey - Unique lookup by id.
- auth_group_name_a6ea08ec_like - Search for group name
- auth_group_name_key - Prevent duplicate names for groups.

### auth_group_permissions
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key|Unique ID|
|group_id|integer|No|None|Foreign key to auth_group.id|Associated group|
|permission_id|integer|No|None|Foreign key to auth_permission.id|Permissions given to group|

#### Indexes -

- auth_group_permissions_pkey - Unique lookup by id.
- auth_group_permissions_group_id_b120cbf9 - Lookup of permissions for a group.
- auth_group_permissions_group_id_permission_id_0cd325b0_uniq - Prevent duplicate permissions within group.
- auth_group_permissions_permission_id_84c5c92e - Lookup of groups with associated permissions.

### auth_permission
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|integer|No|Identity|Primary Key| Unique ID|
|name|varchar(255)|No|None|-|Name of permission|
|content_type_id|Integer|No|None|Foreign key to django_content_type.id|Associated django content type|
|codename|varchar(100)|No|None|-|Code name for permission|

#### Indexes -

- auth_permission_pkey - Unique lookup by id.
- auth_permission_content_type_id_2f476e4b - Retrieve permissions for content type.
- auth_permission_content_type_id_codename_01ab375a_uniq - Prevent duplicate permissions for same content type.

### courses_course
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key| Unique Id|
|name|varchar(120)|No|None|-|Name of course|
|section|varchar(50)|No|None|-|Course section|
|is_active|boolean|No|None|-|If course is active|
|created_at|timestamptz|No|None|-|Date and time course was created|
|updated_at|timestamptz|No|None|-|Date and time course was updated|
|teacher_id|bigint|No|None|Foreign key to accounts_user.id|Teacher who made the course|
|description|text|No|None|-|Course description|
|end_date|date|Yes|None|-|Date course is suppose to end|
|semester|varchar(10)|No|None|-|Semester for course|
|start_date|date|Yes|None|-|Date course is suppose to start|
|course_code|varchar|No|None|-|Code for course|
|banner|varchar(100)|Yes|None|-|Banner for course|
|color|varchar(20)|No|None|-|Color for course|

#### Indexes -

- courses_course_pkey - Unique lookup by id.
- courses_course_teacher_id_846fa526 - Show courses associated with teacher.

### courses_coursegrader
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key| Unique ID|
|assigned_at|timestamptz|No|None|-|Date and time grader was assigned to course|
|course_id|bigint|No|None|Foreign key to courses_course.id|Associated course|
|grader_id|bigint|No|None|Foreign key to accounts_user.id|Grader assigned to course|

#### Indexes -

- courses_coursegrader_pkey - Unique lookup by id.
- courses_coursegrader_course_id_e0180a13 - Show graders assigned to a course.
- courses_coursegrader_grader_id_828a9b58 - Show courses assigned to a grader.
- unique_course_grader - Prevent grader being assigned twice to a course.

### courses_enrollment
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unique ID|
|enrolled_at|timestamptz|No|None|-|Date and time student enrolled|
|course_id|bigint|No|None|Foreign key to courses_course.id|Course student is enrolled in|
|student_id|bigint|No|None|Foreign key to accounts_user.id|Student enrolled in course|

#### Indexes -

- courses_enrollment_pkey - Unique lookup by id.
- courses_enrollment_course_id_2631503e - Show students enrolled in a course.
- courses_enrollment_student_id_aebf8536 - Show courses thats students are enrolled in.
- courses_unique_student_enrollment - Prevent student being enrolled twice in a course.

### discussions_discussion
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key| Unique ID|
|title|varchar(200)|No|None|-|Discussion title|
|description|text|No|None|-|Discussion description|
|attachment|varchar(100)|No|None|-|Discussions can have attachments|
|status|varchar(10)|No|None|-|Discussion status|
|created_at|timestamptz|No|None|-|Date and time created|
|updated_at|timestamptz|No|None|-|Date and time updated|
|author_id|bigint|No|None|Foreign key to accounts_user.id|Teacher who made discussion|
|course_id|bigint|No|None|Foreign key to courses_course.id|Course discussions belongs to|

#### Indexes -

- discussions_discussion_pkey - Unique lookup by id.
- discussions_discussion_author_id_38f3ab52 - Show discussions created by teacher.
- discussions_discussion_course_id_f2a11939 - What course a discussion belongs to.

### discussions_discussionread
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unique ID|
|last_read_at|timestamptz|No|None|-|Date and time discussion was read|
|discussion_id|bigint|No|None|Foreign key to discussions_discussion.id| Associated discussion|
|user_id|bigint|No|None|Foreign key to accounts_user.id| User who read discussion|

#### Indexes -

- discussions_discussionread_pkey - Unique lookup by id.
- discussions_discussionread_discussion_id_0516d163 - Show read records for a discussion.
- discussions_discussionread_user_id_ed2192d5 - Show discussions read by a user.
- unique_discussion_read - Prevent multiple read records for a discussion.

### discussions_discussionreply
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key| Unique ID|
|message|text|No|None|-|Discussion reply|
|created_at|timestamptz|No|None|-|Date and time for reply|
|author_id|bigint|No|None|Foreign key to accounts_user.id|User who replied|
|discussion_id|bigint|No|None|Foreign key to discussions_discussion.id|Id for discussion being replied to.

#### Indexes -

- discussions_discussionreply_pkey - Unique lookup by id.
- discussions_discussionreply_author_id_40de2a8d - Show replies posted by a student.
- discussions_discussionreply_discussion_id_9474eacc - Show what replies belong to which discussion.

### django_admin_log
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|integer|No|Identity|Primary Key| Unique ID|
|action_time|timestamptz|No|None|-|Date and time of admin action|
|object_id|text|Yes|None|-|Id of object|
|object_repr|varchar(200)|No|None|-|Text of object|
|action_flag|smallint|No|None|CHECK(action_flag >=0)|Type of admin action|
|change_message|text|No|None|-|Description of what changes were made|
|content_type_id|integer|Yes|None|Foreign key to django_content_type.id|Type of content in action|
|user_id|bigint|No|None|Foreign key to accounts_user.id| User who did an action in admin|

#### Indexes -

- django_admin_log_pkey - Unique lookup by id.
- django_admin_log_content_type_id_c4bce8eb - Show logs and with content type.
- django_admin_log_user_id_c564eba6 - Show admin actions performed by user.

### django_content_type
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|integer|No|Identity|Primary key| Unique Id|
|app_label|varchar(100)|No|None|-|Name of app|
|model|varchar(100)|No|None|-|Name of model|

#### Indexes -

- django_content_type_pkey - Unique lookup by id.
- django_content_type_app_label_model_76bd3d3b_uniq - Prevent duplicate content types for app and model.

### django_migrations
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key| Unique ID|
|app|varchar(255)|No|None|-|App associated in migration|
|name|varchar(255)|No|None|-|Name of migration|
|applied|timestamptz|No|None|-|Date and time of migration|

#### Indexes -

- django_migrations_pkey - Unique lookup by id. 

### django_session
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|session_key|varchar(40)|No|None|Primary key|Unique session|
|session_data|text|No|None|-|Session information|
|expire_date|timestamptz|No|None|-|Date and time session expires.

#### Indexes -

- django_session_pkey - Unique lookup by session.
- django_session_expire_date_a5c62663 - Show expired sessions.
- django_session_session_key_c0390e0f_like - Session key pattern searches.

### infrastructure_seededcourse
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unqiue ID|
|key|varchar|No|none|UNIQUE|Unique seeded course|
|course_id|bigint|No|None|UNIQUE, Foreign key to courses_course.id| Associated seeded course|

#### Indexes -

- infrastructure_seededcourse_pkey - Unique course lookup by id.
- infrastructure_seededcourse_course_id_key - Prevent multiple seed records for same course.
- infrastructure_seededcourse_key_5a4631cf_like - Seeded course key pattern searches.
- infrastructure_seededcourse_key_key - Prevent multiple course seed keys.
### infrastructure_seededquestion
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unqiue ID|
|key|varchar|No|none|UNIQUE|Unique seeded question|
|quiz_question_id|bigint|No|None|UNIQUE, Foreign key to quizzes_quizquestion.id| Associated seeded quiz question|

#### Indexes -

- infrastructure_seededquestion_pkey - Unique record for seeded question by ID.
- infrastructure_seededquestion_key_502c6cfd_like - Quiz question key pattern searches.
- infrastructure_seededquestion_key_key - Prevent multiple of the same seed key.
- infrastructure_seededquestion_quiz_question_id_key - Prevent multiple of the same quiz question.

### infrastructure_seededquestiontemplate
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unqiue ID|
|key|varchar|No|none|UNIQUE|Unique seeded question template|
|question_template_id|bigint|No|None|UNIQUE, Foreign key to question_bank_questiontemplate.id| Associated seeded question template|

#### Indexes -

- infrastructure_seededquestiontemplate_pkey - Unique template lookup by id.
- infrastructure_seededquestiontemplate_key_76acf122_like - Template key pattern searches.
- infrastructure_seededquestiontemplate_key_key - Prevent mutiple template seed keys.
- infrastructure_seededquestiontemplate_question_template_id_key - Prevent multiple of the same template.

### infrastructure_seededquiz
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unqiue ID|
|key|varchar|No|none|UNIQUE|Unique seeded quiz|
|quiz_id|bigint|No|None|UNIQUE, Foreign key to quizzes_quiz.id| Associated seeded quiz|

#### Indexes -

- infrastructure_seededquiz_pkey - Unique quiz lookup by id.
- infrastructure_seededquiz_key_eb2b6096_like - Quiz pattern searches.
- infrastructure_seededquiz_key_key - Prevent multiple seeded quiz keys.
- infrastructure_seededquiz_quiz_id_key - Prevent multiple of the same quiz.

### infrastructure_seededuser
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key|Unqiue ID|
|key|varchar|No|none|UNIQUE|Unique seeded user|
|user_id|bigint|No|None|UNIQUE, Foreign key to accounts_user.id| Associated seeded user|

#### Indexes -

- infrastructure_seededuser_pkey - Unique user lookup by id.
- infrastructure_seededuser_key_4e7910ac_like - User pattern searches.
- infrastructure_seededuser_key_key - Prevent multiple user seed keys.
- infrastructure_seededuser_user_id_key - Prevent multiple of the same user.

### notifications_notification
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id| bigint|No|Identity|Primary Key| Unique ID|
|title|varchar(200)|No|None|-|Notification title|
|message|text|No|None|-|Contents of notification|
|link|varchar(500)|No|None|-| Link with the notification|
|is_read|boolean|No|None|-|If notification was read|
|created_at|timestamptz|No|None|-|Date and time notification was created|
|course_id|bigint|Yes|None|Foreign key to courses_course.id|Associated course.|
|recipient_id|bigint|No|None| Foreign key to accounts_user.id|User gets notifications|

#### Indexes -

- notifications_notification_pkey - Unique lookup by id.
- notifications_notification_course_id_2a871310 - Notifications belong to a specific course.
- notifications_notification_recipient_id_d055f3f0 - Notifications that belong to a specific user.

### question_bank_assignmentquestion
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary Key| Unique ID|
|added_at|timestamptz|No|None|-|Date and time question added to assignment|
|assignment_id|bigint|No|None|Foreign key to assessments_assignment.id| Associated assignment|
|question_template_id|bigint|No|None|Foreign key to question_bank_questiontemplate.id| Question template added to assignment|

#### Indexes -

- question_bank_assignmentquestion_pkey - Unique lookup by id.
- question_bank_assignmentquestion_assignment_id_6517b2e8 - Questions that belong to a specific assignment.
- question_bank_assignmentquestion_question_template_id_a8cd3cde - Lookup assignments using a question template.
- unique_assignment_question_template - Prevent same question template being added to assignment multiple times.

### question_bank_questiontemplate
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key| Unique ID|
|problem_type|varchar(20)|No|None|-|Type of problem|
|subject|varchar(100)|No|None|-|Subject question belongs to|
|unit|varchar(100)|No|None|-|Unit question belongs to|
|topic|varchar(100)|No|None|-|Topic of question|
|formula|jsonb|No|None|-|Formula used by template|
|answer_template|jsonb|No|None|-|Template for answer|
|difficulty|varchar(10)|No|None|-|Diffculty of question|
|created_at|timestamptz|No|None|-|Date and time template was created.
|course_id|bigint|Yes|None|Foreign key to courses_course.id|Associated course|
|hint|text|No|None|-|Hint given for solving question|
|source_reference|jsonb|No|None|-|Questions source material|

#### Indexes -

- question_bank_questiontemplate_pkey - Unique lookup by ID.
- question_bank_questiontemplate_course_id_a9112a69 - Question templates associated with a course.

### question_bank_templatevariation
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key|Unique ID|
|parameters|jsonb|No|None|-|Parameters for question variation|
|correct_answer|jsonb|No|None|-|Correct answer to question variation|
|rendered_question|text|No|None|-|Question displays for user|
|question_template_id|bigint|No|None|Foreign key to question_bank_questiontemplate.id|Original template|

#### Indexes -

- question_bank_templatevariation_pkey - Unique lookup by id.
- question_bank_templatevariation_question_template_id_326679a0 - Variations of a question template.

### quizzes_quiz
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key|Unique ID|
|title|varchar(200)|No|None|-|Quiz title|
|description|text|No|None|-|Quiz description|
|due_at|timestamptz|Yes|None|-|Quiz due date|
|weight|integer|No|None|CHECK (weight >= 0)|Weight of quiz|
|attempts_allowed|integer|Yes| None| CHECK (attempts_allowed >= 0)| Number of attempts allowed|
|created_at|timestamptz|No|None|-|Date and time quiz created|
|course_id|bigint|No|None|Foreign key to courses_course.id|Course quiz belongs to|
|status|varchar(10)|No|None|-|status of quiz|

#### Indexes -

- quizzes_quiz_pkey - Unique lookup by id.
- quizzes_quiz_course_id_6476d9c4 - Quizzes belong to a course

### quizzes_quizattempt
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key|Unique Id|
|attempt_number|integer|No|None|CHECK (attempt_number >= 0)| Number of attempts on quiz by student|
|status|varchar(12)|No|None|-|Current attempt status|
|grading_status|varchar(12)|No|None|-|Current grading status|
|started_at|timestamptz|No|None|-|Date and time quiz started|
|expires_at|timestamptz|Yes|None|-|Date and time quiz expires|
|submitted_at|timestamptz|Yes|None|-|Date and time quiz submitted|
|graded_at|timestamptz|Yes|None|-|Date and time quiz graded|
|score|numeric(7,2)|Yes|None|-|Score on quiz|
|points_possible|numeric(7,2)|No|None|-|Max points possible for quiz|
|quiz_id| bigint|No|None|Foreign key to quizzes_quiz.id| Quiz being attempted|
|student_id|bigint|No|None|Foreign key to accounts_user.id|Student taking quiz|
|answers|jsonb|No|None|-|Students answers for quiz|
|manual_grades|jsonb|No|None|-|Manual assigned grades|
|question_results|jsonb|Yes|None|-|Results for questions on quiz|

#### Indexes -

- quizzes_quizattempt_pkey - Unique lookup by id.
- quizzes_quizattempt_quiz_id_da54d53d - Show number of attempts on a quiz.
- quizzes_quizattempt_student_id_d3bbb5b6 - Show student's quiz attempts for a quiz.
- unique_student_quiz_attempt_number - Prevent duplicate number of attempts for a student.

### quizzes_quizquestion
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key|Unique ID|
|points_possible|integer|No|None|CHECK (points_possible >= 0)| Max points possible for question|
|position|integer|NO|None|CHECK(position >=0)|Position of question on quiz|
|question_template_id|bigint|No|None|Foreign key to question_bank_questiontemplate.id|Associated question template|
|quiz_id|bigint|No|None|Foreign key to quizzes_quiz.id|The quiz the question belongs to|
|template_variation_id|bigint|No|None|Foreign key to question_bank_templatevariation.id|Variation of question used for quiz

#### Indexes -

- quizzes_quizquestion_pkey - Unique lookup of ID.
- quizzes_quizquestion_question_template_id_b7d582c7 - Quiz questions using a template.
- quizzes_quizquestion_quiz_id_a4c4f532 - Questions that belong to a quiz.
- quizzes_quizquestion_template_variation_id_823aea12 - Using a specific template to lookup quiz questions

### quizzes_quizquestiontiming
| Column | Type | Null | Default | Constraints | Description |
|--------|------|------|---------|-------------|-------------|
|id|bigint|No|Identity|Primary key|Unique ID|
|seconds|integer|No|None|CHECK (seconds >= 0)|Number of seconds spent on a question|
|opened_at|timestamptz|Yes|None|-|date and time when question is opened|
|first_opened_at|timestamptz|Yes|None|-|Date and time first time question is opened|
|visit_count|integer|No|None|CHECK(visit_count >= 0)| Number of times a question was visited|
|updated_at|timestamptz|No|None|-|Date and time question time was updated|
|attempt_id|bigint|No|None|Foreign key to quizzes_quizattempt.id|Associated quiz attempt|
|question_id|bigint|No|None|Foreign key to quizzes_quizquestion.id|Specific question being timed|

#### Indexes -

- quizzes_quizquestiontiming_pkey - Unique lookup of id.
- quizzes_quizquestiontiming_attempt_id_69787c3e - Question timing records for a quiz attempt.
- quizzes_quizquestiontiming_question_id_647e3039 - Question timing records for specfic question.
- unique_attempt_question_timing - Prevents multiple of the same timing records for question and quiz.


# Relationships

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

# Design Decisions

Foreign keys are used to connect related data such as courses, assignments, quizzes, and enrollments to help maintain the integrity of the data. As well to prevent unrelated or invalid records from being associated with one another. Such as how, Mira uses email addresses for authentication instead of usernames to prevent multiple accounts from using the same email since this is meant for a school environment.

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
