##### Section 1

### Demo 1 : 

Goal: Allow students and teachers to create an account, log into Mira, access their courses or create a new one, dashboard navigation, and create / begin a quiz or assignment from the question bank. 

Requirements:

# Landing Page - / - Julkan Mroz

- LAND-1: Display generic landing page when an unauthenticated user is at the url root.                                   : Landing page display for user not logged in.        
- LAND-2: Display a description of Mira and its purpose.                                                                  : Landing page has description of what Mira is.       
- LAND-3: Provide a clear navigation Login button that redirects users to /login.                                         : Login button takes user to /login page.              
- LAND-4: Provide a clear navigation Register button that redirects users to /register.                                   : Register button takes user to /register page.       
- LAND-5: Authenticated users must be redirected directly to the course list page.                                        : Logged in users redirected to courses automatically.  
- LAND-6: Use Bootstrap for page styling.                                                                                 : Page looks nice and visually appealing for user.     

- FAILURE CASE - User can't access landing page, or can but can't be see page navigation buttons. Or is not redirected upon logging in or accessing pages.

## Accounts - /account - Roman Ralon

- ACC-1: Enforce only unique accounts, no duplicate users.                                                                : There should be no duplicate users allowed. 
- ACC-2: Enforce that each account is associated with a unique email address.                                             : The account needs to have a unique email.
- ACC-3: Store basic information such as user first name, last name, and email address.                                   : A account should store basic user information.
- ACC-4: Users can update their account information.                                                                      : A user can change their account information if needed.
- ACC-5: Store an optional profile picture for users that can be edited.                                                  : A user can upload a profile picture for their account. 
- ACC-6: Display account information and allow editing on account fields.                                                 : The account page should display the users information.
- ACC-7: On the acocunts page, allow users to view their role.                                                            : User can see their role from account page. 
- ACC-8: Use Bootstrap for styling.                                                                                       : Page looks nice and visually appealing for user.

- FAILURE CASE - Users cant access account page or make changes to their account along with not seeing their role or picture.

## Shared / Public - Shared Components - Brian Cazares

- PUB-1: Display a navigation header and footer across the entire application.                                            : User can view consistent header and footer across Mira. 
- PUB-2: For authenticated users, their profile name and picture will be displayed on the header navbar.                  : Logged in users can see name and profile displayed in the header.
- PUB-3: For authenticated users, logout can be accessed from anywhere in the site.                                       : Within the header the user should be able to logout. 

- FAILURE CASE - Users can't see or access header or footer. The header or footer is not consistent across all pages. 

## Login - /login - Julkan Mroz

- LOG-1: Allow registered users to log in with email and password.                                                        : Registered user can log in with correct credentials. 
- LOG-2: On successful login redirect, redirect users to the course list page.                                            : Successful login redirects user to /courses.         
- LOG-3: Allow users to go back to the landing page from the login page.                                                  : User can return to landing page from login page.      
- LOG-4: Display helpful error messages when invalid credentials are entered.                                             : Invalid credentials display an error message.        
- LOG-5: Display the user's role and redirect to the home page when authenticated.                                        : Logged-in User redirected to home page and see role. 
- LOG-6: Use Bootstrap for page styling.                                                                                  : Page looks nice and visually appealing for user.   

- FAILURE CASE - Users can't login and isnt automatically redirected to course page. Invalid credentials get accepted and user receives no message. 

## Home page - /courses - Kevin Martinez

- HOME-1: Display all courses associated with the logged in user.                                                         : User sees only courses associated with their account. 
- HOME-2: Each course listing displays the course name and section.                                                       : Each course displays its name and section.            
- HOME-3: Allow navigation to a specific course page.                                                                     : Clicking a course opens its course's page {course_id}
- HOME-4: Display a helpful message when no courses are available.                                                        : Users without courses see a helpful message.          
- HOME-5: Distinguish active and inactive courses.                                                                        : Courses are labeled active or inactive.               
- HOME-6: Users can search for courses by name or section.                                                                : Searching a course name/section shows matching courses             
- HOME-7: Users can filter for courses based on course name.                                                              : Filtering by course name displays matching courses.   
- HOME-8: A teacher can navigate to a course creation page.                                                               : Teachers can navigate to the course creation page.    

- FAILURE CASE - User see courses their are not assigned or can access them through the url. 

## Course Creation - /create-course - Fatima Raza 

- CC-1: The /create-course page displays a course creation form to teachers on dashboard.                                 : Teachers can access course creation page from home page.
- CC-2: The /create-course page is not available to students and redirects them to the course list.                       : Students can't see course creation page.
- CC-3: The form requires a course name and section with optional course code, course description fields, and banner.     : Teachers can input info about the course along with a banner.
- CC-4: The form allows users to set the course as active immediately.                                                    : Once created the course is active immediately. 
- CC-5: On valid submission, a new course object is created and the teacher who created it is assigned to it.             : Teacher should see the course on home page and access the course.
- CC-6: If a duplicate course exists, an error is thrown and supplied.                                                    : Teacher can't make a course with the same name as a previous course.
- CC-7: The form has a submission button that will trigger validation and creation-handling.                              : The form handles creation-handling and submission will trigger validation. 
- CC-8: Use Bootstrap for styling.                                                                                        : Page looks nice and visually appealing for user.

- FAILURE CASE - Teacher can create duplicate course or without inputting all fields first upon creation. Course is not active immediately when course created. 

## Course Dashboard - /{course_id} - Brian Cazares

- DASH-1: The page should display the selected course name, section, and instructor.                                      : Dashboard displays course name, section, and instructor.                             
- DASH-2: Users are able to see pages Class List, Assignments, Grades, and Quizzes.                                       : User can navigate to Class List, Assignments, Grades, and Quizzes.                  
- DASH-3: Display notifications based on the user's role and most recent notifications in a widget.                       : User sees role-based notifications and the most recent notifications in a widget.    
- DASH-4: Unauthenticated users cannot reach /{course_id} and are instead redirected to the landing page.                 : Unauthenticated users trying to access a course are redirected to the landing page.  
- DASH-5: Provide navigation back to the /courses page from the dashboard.                                                : User can return to /courses from the dashboard.                                      
- DASH-6: User not associated with {course_id}, cannot access it with the url and is redirected back to dashboard.        : If user not in course tries accessing should be redirected to dashboard.    
- DASH-7: Display whether the course is active or inactive.                                                               : Dashboard displays whether the course is active or inactive.                         
- DASH-8: Use Bootstrap for styling.                                                                                      : Page looks nice and visually appealing for user.     

- FAILURE CASE - Users do not see automatically other pages and widgets when accessing course dashboard. Unathenticated user can access course dashboard.

## Teacher Dashboard- /{course_id} - Kevin Martinez

- TDASH-1: Teachers can navigate to class list, assignments, grades, question-bank and quizzes for the associated course. : Teacher can navigate to pages listed.              
- TDASH-2: Dashboard display assignments awaiting grading.                                                                : Teacher sees assignments awaiting grading.         
- TDASH-3: Display a statistic snapshot for the entire course detailing class averages and other helpful stats.           : Teacher sees course statistics and class averages. 

- FAILURE CASE - Teacher can't see assignments waiting grading nor statistics and class averages. 

## Student Dashboard- /{course_id} - Kevin Martinez

- SDASH-1: Student can navigate to class list, assignments, grades, and quizzes for the associated course                 : Student can navigate to pages listed.         
- SDASH-2: The dashboard displays assignments awaiting submission.                                                        : Student sees assignments awaiting submission. 
- SDASH-3: The dashboard displays the student's current overall grade.                                                    : Student sees their overall course grade.      
- SDASH-4: The dashboard displays overdue work.                                                                           : Student sees overdue assignments and quizzes. 

- FAILURE CASE - Student can't see assignments or grade from the dashboard.
 
## Classlist - /{course_id}/classlist - Brian Cazares

- CLASS-1: See all students and teachers in a course, labels for which is student and which intructor.                    : All users part of the course should be displayed.
- CLASS-2: Show contact info (email as a link) for instructor that can be copied.                                         : Teachers email should be seen at the top of classlist.
- CLASS-3: Use Bootstrap for styling.                                                                                     : Page looks nice and visually appealing for user.

- FAILURE CASE - Not all users are displayed at all or correctly. Teachers email not displayed at the top of the page. 

## Teacher Classlist - /{course_id}/classlist - Brian Cazares

- TCLASS-1: Teacher should be able to view and add students from page with proper buttons.                                : Teacher can see students and new students.
- TCLASS-2: Teacher should receive error with helpful message if trying to add student that doesn't exist.                : Teacher sees message trying to add student that doesnt exist.
- TCLASS-3: Teacher should be able to remove a student from a classlist, in turn removing student from class as a whole.  : Teacher removes student from course, and student has no longer access to course. 
- TCLASS-4: Teacher should see contact info for every student.                                                            : Teacher should see email for every student. 

- FAILURE CASE - Teacher can add a student that doesnt exist or student still has access after being deleted from the course. 

## Student Classlist - /{course_id}/classlist - Brian Cazares

- SCLASS-1: See all classmates, but should not see contact info.                                                          : Student can see classmates, but not their email.
- SCLASS-2: See only instructors contact info, and link to copy email.                                                    : Student should only see email for teacher.

- FAILURE CASE - Student sees emails for all classmates and not for teacher.

## Students - /{course_id}/Quiz Page - Hammy Siddqui

- SQUIZ-1: Page showing all quizzes assigned to student with due date, along with how many attempts left for the quiz.    : Student can see all quizzes assigned along with due date, and attempts.
- SQUIZ-2: Next to the quiz should be a "Start This Quiz" button.                                                         : Student can start a quiz from this page. 
- SQUIZ-3: When a student is filling out a answer to a problem the answers should be saved.                               : Student can see answers being saved during quiz attempt.
- SQUIZ-4: If a student runs out of time, the quiz should submit with the current saved answers, gives zero to not saved. : Students quiz automatically submitted and saved answers should receive grade.
- SQUIZ-5: When finishing a quiz a student should see their grade and answers after submission.                           : When the student submits their quiz they should see their grade for the quiz.
- SQUIZ-6: A student can review their answers for the quiz once its complete.                                             : Student should see what answers were right vs which were wrong. 
- SQUIZ-7: Use Bootstrap for styling.                                                                                     : Page looks nice and visually appealing for user

- FAILURE CASE - Students can't access quizzes or answers are not saved when filling out a quiz.

## Question Bank - Laura Bautista

- QB-1: In the question bank page, teachers can view template questions with a readable example question and answer for the template. : Teachers can view question templates with examples.             
- QB-2: The question bank is filterable/sortable by subject.                                                                          : Teachers can filter question templates by subject.              
- QB-3: In quiz and assignment creation, a teacher can insert template questions from the question bank.                              : Teachers can add question templates to quizzes and assignments. 
- QB-4: Auto-grader indicates what answers are wrong.                                                                                 : Auto-grader identifies and flags incorrect answers.           
- QB-5: Use Bootstrap for styling.                                                                                                    : Page looks nice and visually appealing for user.     

- FAILURE CASE - Teachers can't access or add questions from question bank into a assignment or quiz.

## Teacher Assignments / Submission - /{course_id}/Assignments - Roman Ralon

- TASUB-1: Box for creating a new assignment.                                                                                         : Teacher can create a new assignment from assignment page. 
- TASUB-2: Teacher have interface to create doc the holds subset of problems.                                                         : Teacher can create a assignment from the question bank.
- TASUB-3: Two files should be created once problems have been choosen (Assignment, Assignment_ANSWER_KEY).                           : Teacher can see two files created when assignment created. One for the teacher other for student.
- TASUB-4: Use Bootstrap for styling.                                                                                                 : Page looks nice and visually appealing for user.

- FAILURE CASE - Teacher can't create an assignment or assign problems from the question bank.

## Student Assignments / Submission - /{course_id}/Assignments - Roman Ralon

- SASUB-1: Able to view all assignments assigned and download file associated with the assignment.                                    : Student can see assignments and download the assignment from assignment page.
- SASUB-2: Is able to submit the completed homework assignment to a submission folder.                                                : Student has a submission folder to upload completed assignment. 
- SASUB-3: Student is able to leave comment with submission.                                                                          : Student can leave a comment before submitting assignment. 
- SASUB-4: Student is able to view feedback from teacher on a given assignment.                                                       : If teacher leaves feedback student can access it from assignment page. 
- SASUB-5: Use Bootstrap for styling.                                                                                                 : Page looks nice and visually appealing for user.

- FAILURE CASE - Students can't access or download assignment or make a submission with a comment.

Depends on: Database setup, user creation and authentication, teacher and students roles, course creation and enrollment, dashboard navigation and pages, quiz and question bank models, along with auto-grader feature for quizzes.

### Demo 2 : 

Goal: Expand Mira by allowing users to view classroom statistics, introduce a grader role with limited permissions, and provide teachers with a secure way to reset their passwords that they can reset through email.

Requirements:

## Statistics - Brian Cazares

- STATS-1: Implement a reusable class average statistic function to render the class average on /statistics and the dashboard.        : Class average is calculated/displayed on statistics page and dashboard. 
            Class average uses both assignments and quizzes to calculate its percentage.
- STATS-2: Implement a reusable statistic function to render 75th, 50th, 25th, 10th percentile statistics.                            : Statistics page displays 75th, 50th, 25th, and 10th percentiles.        
- STATS-3: Implement a reusable statistic function to render pending assignment gradings #.                                           : Number of assignments awaiting grading is displayed.                    
- STATS-4: Implement a reusable statistic function to render incomplete assignments / quizzes #.                                      : Number of incomplete assignments and quizzes is displayed.              
- STATS-5: Implement a reusable statistic function to render total enrolled students #.                                               : Total number of enrolled students is displayed.                         
- STATS-6: Track time spent per question.                                                                                             : Time spent answering each question is recorded.        
- STATS-7: Implement a reusable statistic function to render number of quizzes still needed to be completed.                          : Number of quizzes still need to be completed is displayed               
- STATS-8: Use Bootstrap for styling.                                                                                                 : Page looks nice and visually appealing for user.  

- FAILURE CASE - Users can't see statistics on dashboard for each course.

## Grader Role - Kevin Martinez

- GUSER-1: A separate role from teacher and student.                                                                                  : During account creation user can choose grader role now seperate from teacher or student.
- GUSER-2: When logged in graders should be able to view a course, but only see the assignments page, and grades page.                : Graders should only view assignments, and grades page when viewing a course.
- GUSER-3: A grader should only be able to make changes to grades.                                                                    : Graders can make changes to a students grades.
- GUSER-4: A grader should not be able to create any new type of assignment, test or announcement.                                    : Graders do not have the same permissions as a teacher for a course.
- GUSER-5: Grader should be able to see students info.                                                                                : Graders can view students information
- GUSER-6: Graders should be able to leave comments.                                                                                  : Graders make comments on a students submission along with the grade. 

- FAILURE CASE - Grader role has permissions to classlist, or quizzes pages. A grader makes changes to assignment or quiz. 

## Forgot Password - /forgot-password - Roman Ralon

- FORGOT-1: A button on login page saying "Forgot Password" directing to reset password.                                              : Users have forgot password link on login page. 
- FORGOT-2: If student user is active, should receive message to contact school admin to reset password.                              : Students should not be able to reset password and receive helpful message. 
- FORGOT-3: Teacher account should be let into reset password page.                                                                   : Teachers are allowed and should receive email after inputting email.
- FORGOT-4: If an account exists, an email is sent containing a link to /password/reset/{token}.                                      : The email link should use a token for encryption.
- FORGOT-5: The token is random, single-use, and expires one hour after issue.                                                        : Email link expires after 1 hour. 
- FORGOT-6: Use Bootstrap for styling.                                                                                                : Page looks nice and visually appealing for user.   

- FAILURE CASE - Students able to reset password. A link gets sent without a token in the link.

## Password Reset - /reset-password/token - Roman Ralon

- RESET-1: User puts in email, should accept even if user has no account.                                                             : User puts email and gets accepted no matter what.
- RESET-2: Labeled New Password and Confirm Fields, with a save button after email entered.                                           : User inputs new password and confirms password and clicks save.
- RESET-3: On success the password is updated, the user logged in and redirected to /courses.                                         : On success user gets redirected to view their courses.
- RESET-4: Use Bootstrap for styling.                                                                                                 : Page looks nice and visually appealing for user.   

- FAILURE CASE - User gets declined putting email, or is not redirected automatically upon successful password reset.
 
## Email - Roman Ralon

- MAIL-1: A Mailpit (or MailHog) container receives all mail the application sends,                                                   : Emails sent by Mira appear in Mailpit or MailHog web UI and are not sent externally. 
         with its web UI published to the host. No mail leaves the developer’s machine.
- MAIL-2: User can access mail from header of Mira.                                                                                   : User sees mail link in header and gets redirected to mai.

- FAILURE CASE - Users can't access mail, or dont receive emails. 

Depends on: Demo 1 functionality, role-based permissions, course enrollment, assignment and quiz grading data, database setup, and email functionality through Mailpit when resetting a password.

## Teacher - /{course_id}/Quiz Page - Hammy Siddiqui

- TQUIZ-1: Teacher should be able to create new quiz from 5 problem types from the supplied Question Bank.                : Teacher can create a quiz from quiz page.
- TQUIZ-2: Each Quiz should have a due date assigned, weight of assignment and class (course_id).                         : Teacher can assign a dute date, and weight during quiz creation.
- TQUIZ-3: Quizzes should have attempts either 1 to infinite.                                                             : Teacher can assign a number of attempts during quiz creation.
- TQUIZ-4: Once a quiz has been created, teacher can see which students completed it vs which ones did not.               : Teacher has a simple view to see which students completed. "Students completed 25/30"
- TQUIZ-5: Allow published or drafted quizzes to be edited                                                                : Teacher is able to edit a quiz and add problems or change date / time.
- TQUIZ-6: Allow quizzes to be deleted                                                                                    : Teacher removes drafted or published quizzes.
- TQUIZ-7: Use Bootstrap for styling.                                                                                     : Page looks nice and visually appealing for user.

- FAILURE CASE - Teacher can't create a quiz or see how many students have completed the quiz.

## Overall Grades -  /{course_id}/Grades - Fatima Raza

- GRADE-1: Display name of course along with assignments created.                                                                     : Users can see grades for all assignments
- GRADE-2: Use Bootstrap for styling.                                                                                                 : Page looks nice and visually appealing for user.

- FAILURE CASE - Users cannot see grades.

## Teacher Grades - /{course_id}/Grades - Fatima Raza

- TGRADE-1: Teachers can add,edit, the weights of an assignment here.                                                                 : Teacher can add and edit assignments through grades page.
- TGRADE-2: Teachers should completation status along with grade for each student for assignment/quiz, along with submission comments.: Teacher can see status for each student when viewing an assignment. 
- TGRADE-3: Within the assignment view teacher should be able to make comments.                                                       : Teacher can make comments when viewing the assignment. 

- FAILURE CASE - Teacher can't add assignments or see status for students along with can't make comments on a students submission.

## Student Grades - /{course_id}/Grades - Fatima Raza

- SGRADE-1: Display overall grade in the class.                                                                                       : Student can see overall grade for course at the top of the page. 
- SGRADE-2: See a list of all assignments/quizzes along with grade for the assignment.                                                : Student can see a list view of all assignments/quizzes along with their grade for the assignment.
- SGRADE-3: Student can tell a teacher commented on the assignment.                                                                   : Student can see comments a teacher made for the assignment. 
- SGRADE-4: If comment exceeds 60 characters student should have link to take them to the assignment to see the full comment.         : Student can click on comment if its longer than 60 characters.

- FAILURE CASE - Students can't see comments, overall grade, or individual grades for an assignment. 

## Auto-Grader - Laura Bautista

- QAUTO-1: On quiz creation, the problem types should have answers generated along with them.                             : Creating a supported question type also generates its answer.               
- QAUTO-2: Students quiz and quiz answers are compared after submission, and automatically giving a student a grade.      : Submitted quiz answers are compared against correct answers and student receives a grade. 
- QAUTO-3: Questions such as fill in the blank, will not be graded and instead student will receive helpful message.      : Questions requiring teacher review are not automatically graded and display "Pending Review from your teacher". 

- FAILURE CASE - Auto-Grader does not work upon a students submission of a quiz.

## Question Bank - Laura Bautista

- QB-1: In the question bank page, teachers can view template questions with a readable example question and answer for the template. : Teachers can view question templates with examples.             
- QB-2: The question bank is filterable/sortable by subject.                                                                          : Teachers can filter question templates by subject.              
- QB-3: In quiz and assignment creation, a teacher can insert template questions from the question bank.                              : Teachers can add question templates to quizzes and assignments. 
- QB-4: Auto-grader indicates what answers are wrong.                                                                                 : Auto-grader identifies and flags incorrect answers.           
- QB-5: Use Bootstrap for styling.                                                                                                    : Page looks nice and visually appealing for user.     

- FAILURE CASE - Teachers can't access or add questions from question bank into a assignment or quiz.

## Account Creation /createaccount - Fatima Raza

- ACREATE-1: A link on home page to create an account next to login button.                                               : Registration link on landing page.                    
- ACREATE-2: A link on login page saying "Dont have an account yet? Register Here".                                       : Registration link on /login page.                     
- ACREATE-3: Collect user information, role, email, and password.                                                         : User is able to put information for account creation. 
- ACREATE-4: If a account with that email exists there should be an error.                                                : User rejected if they use email that is already taken.     
- ACREATE-5: Use Bootstrap for styling.                                                                                   : Page looks nice and visually appealing for user.    

- FAILURE CASE - A user cant access account creation page or is able to create an account with email or name that is already taken.

### Demo 3 :

Goal: Improve communication and organization within Mira by allowing users to receive notifications, participate in classroom discussions, and keep track of assignments and quizzes through a calendar.

Requirements:

## Notifications - Roman Ralon

- NOTIF-1: Display notifications associated with the user as well as have /notifications page.                                        : User can see notifications on course dashboard.
- NOTIF-2: Notify students when teachers submit feedback, grade changes, new assignments/quizzes, and announcements.                  : Students receive notification when teachers submits feedback.
- NOTIF-3: Notify teachers when a student's grade falls below 50%, student submissions, and grade updates from grader.                : Teachers receive notification if students grade fall below 50%.
- NOTIF-4: Notify graders when a student's submits work.                                                                              : Graders receive notification if students submits an assignment.
- NOTIF-5: Allow notifications to be sorted by creation date.                                                                         : Users can sort notifications based on creation date. 
- NOTIF-6: Allow notifications to be deleted.                                                                                         : Users can delete notifications
- NOTIF-7: Allow teachers to send notifications to students.                                                                          : Teachers can send notifications out to students.
- NOTIF-8: Send notification emails to Mailpit.                                                                                       : Users receive notifications in Mailpit.
- NOTIF-9: Use Bootstrap for styling.                                                                                                 : Page looks nice and visually appealing for user.   

- FAILURE CASE - Users dont receive notifications in dashboard or email. Users can't view or delete notifications.

## Discussions - Fatima Raza

- DISCUSS-1: A page along with other pages within a course thats labeled Discussions.                                                 : Students & Teachers have access to discussions page.
- DISCUSS-2: Allow teachers to create discussions with titles, descriptions, and attachments.                                         : Teachers can create discussions with info and attachments that can be added.
- DISCUSS-3: Students can view discussion board and make a reply to the teachers post.                                                : Students can view a discussion and make a reply to the discussion.
- DISCUSS-4: Prevent graders from accessing discussions page.                                                                         : Graders cannot access this page. 
- DISCUSS-5: Users should see which discussions have been read and which have not.                                                    : Students & Teachers can see which discussions have been read and which haven't been.
- DISCUSS-6: Use Bootstrap for styling.                                                                                               : Page looks nice and visually appealing for user.  

- FAILURE CASE - Teachers can't create or assign a discussion. Students can't make a reply to a teachers post. Graders can access this page.

## Calendar - Kevin Martinez

- DATE-1: Display a "Work to do" widget for user to be able to access on home page.                                                   : User can see Work to do section
- DATE-2: User should be able to click on "Work To Do" and redirected to /calender.                                                   : When clicking user gets redirected and can see their calender.
- DATE-3: Display assignments and quizzes on the calendar.                                                                            : User should see assignments and quizzes on calender based on date.
- DATE-4: Color-code calendar entries by course for each assignment.                                                                  : Each assignment is color coded based on course its assigned from.
- DATE-5: Allow students to navigate directly to assignments from the calendar.                                                       : Students can click on the assignment and be taken to it from the calender.
- DATE-6: Use Bootstrap for styling.                                                                                                  : Page looks nice and visually appealing for user.    

- FAILURE CASE - Users can't access calender or calender does display assignments or quizzes based on course for the user.

## Grader Role - Kevin Martinez

- GUSER-1: A separate role from teacher and student.                                                                                  : During account creation user can choose grader role now seperate from teacher or student.
- GUSER-2: When logged in graders should be able to view a course, but only see the assignments page, and grades page.                : Graders should only view assignments, and grades page when viewing a course.
- GUSER-3: A grader should only be able to make changes to grades.                                                                    : Graders can make changes to a students grades.
- GUSER-4: A grader should not be able to create any new type of assignment, test or announcement.                                    : Graders do not have the same permissions as a teacher for a course.
- GUSER-5: Grader should be able to see students info.                                                                                : Graders can view students information
- GUSER-6: Graders should be able to leave comments.                                                                                  : Graders make comments on a students submission along with the grade. 
- GUSER-7: Teacher can add a grader to their course from the classlist page.                                                          : The teacher can see a list of graders and choose one to assign to their course. 
- GUSER-8: Graders should see/view assignments/quizzes but can't make any changes.                                                    : Grader goes to a course and can view an assignment but not make any edits to it.
- GUSER-9: Grader should be able to download that assignment to grade.                                                                : The grader can see and download the submission file from the student. 

- FAILURE CASE - Grader role has permissions to classlist, or quizzes pages. A grader makes changes to assignment or quiz. 

## Teacher - /{course_id}/Quiz Page - Hammy Siddiqui

- TQUIZ-1: Teacher should be able to create new quiz from 5 problem types from the supplied Question Bank.                : Teacher can create a quiz from quiz page.
- TQUIZ-2: Each Quiz should have a due date assigned, weight of assignment and class (course_id).                         : Teacher can assign a dute date, and weight during quiz creation.
- TQUIZ-3: Quizzes should have attempts either 1 to infinite.                                                             : Teacher can assign a number of attempts during quiz creation.
- TQUIZ-4: Once a quiz has been created, teacher can see which students completed it vs which ones did not.               : Teacher has a simple view to see which students completed. "Students completed 25/30"
- TQUIZ-5: Allow published or drafted quizzes to be edited                                                                : Teacher is able to edit a quiz and add problems or change date / time.
- TQUIZ-6: Allow quizzes to be deleted                                                                                    : Teacher removes drafted or published quizzes.
- TQUIZ-7: Use Bootstrap for styling.                                                                                     : Page looks nice and visually appealing for user.
- TQUIZ-8: Student can see full list of questions that were right and which were wrong after submitting quiz with grade.  : Student can grade for quiz and which problems were right or wrong.
- TQUIZ-9: Questions that were found correct during the first attempt do not appear on the second attempt.                : Student can see only questions they got wrong on the second attempt of a quiz.
- TSQUIZ-1: Build the logic for a tracker for student quizzes that tracks how much time a student spent on a question     : Statistics for time spent on questions are available to the teacher on the dashboard or stats page. 
- TSQUIZ-2: Time Segment Tracking Per Visit/Revisit  for students for quiz questions                                      : In the background, Mira is tracking the time spent on a question for the student. 
- TSQUIZ-3: Student Quiz Attempts and QuizQuestionAttempt must be linked, with questions linked to students quiz attempt. : Timing data can be identified by quiz attempt and question.
- TSQUIZ-4: Students need to be able to see each quiz question on its own page to track time for each question.           : Student logs in, starts a quiz, and has each question render as its own separate page.

- FAILURE CASE - Teacher can't create a quiz or see how many students have completed the quiz.

## Statistics - Brian Cazares

- STATS-1: Implement a reusable class average statistic function to render the class average on /statistics and the dashboard.        : Class average is calculated/displayed on statistics page and dashboard. 
            Class average uses both assignments and quizzes to calculate its percentage.
- STATS-2: Implement a reusable statistic function to render 75th, 50th, 25th, 10th percentile statistics.                            : Statistics page displays 75th, 50th, 25th, and 10th percentiles.        
- STATS-3: Implement a reusable statistic function to render pending assignment gradings #.                                           : Number of assignments awaiting grading is displayed.                    
- STATS-4: Implement a reusable statistic function to render incomplete assignments / quizzes #.                                      : Number of incomplete assignments and quizzes is displayed.              
- STATS-5: Implement a reusable statistic function to render total enrolled students #.                                               : Total number of enrolled students is displayed.                         
- STATS-6: Track time spent per question.                                                                                             : Time spent answering each question is recorded.        
- STATS-7: Implement a reusable statistic function to render number of quizzes still needed to be completed.                          : Number of quizzes still need to be completed is displayed               
- STATS-8: Use Bootstrap for styling.                                                                                                 : Page looks nice and visually appealing for user.  

- FAILURE CASE - Users can't see statistics on dashboard for each course.

Depends on: Demo 1 and Demo 2 functionality, user accounts and roles, course enrollment, assignments and quizzes, grading and feedback functionality, notification and discussion database models. 

### Demo 4 :

Goal: Improve Mira's overall appearance, usability, and performance by refining the user interface, providing additional learning resources for students, and testing the system's database performance.

Requirements:

## UI and Refinement - Fatima Raza

- UI-1: Support switching between dark mode and light mode from header.                                                               : Users can switch from light to dark mode.
- UI-2: Use consistent color coding for courses that a user may assign to a course by a teacher.                                      : Teachers can add a color to the course.
- UI-3: Allow a teacher to add or change a course banner from course dashboard on an already created course.                          : Teacher can add a banner or change it from course dashboard widget.
- UI-4: Have a fuzzy search bar for "Grade submissions" to filter based on assignment and student on Grades page.                     : Teachers can search and filter submissions based on student and assignment.
- UI-5: Have students overall course grade widget display right under notifications widget.                                           : Student can see overall course grade higher on the dashboard page.
- UI-6: Ensure consistent styling across pages using Bootstrap.                                                                       : All pages have nice styling.

- FAILURE CASE - Users cant change page color or assign colors to a course. Users dont have quick access between pages.

## Student Resources - Laura Bautista

- HELP-1: Provide textbook links alongside assignments for students to access.                                                        : Students can access a textbook in assignments page.
- HELP-2: Allow students to download textbooks.                                                                                       : Students can download the textbook.
- HELP-3: Provide question hints after three failed attempts from this resource.                                                      : A student can see a hint on a quiz if fail after 3 attempts for a question.

- FAILURE CASE - Students can't access textbook or receive hints.

## Assignments / Submission - /{course_id}/Assignments - Roman Ralon

- TASUB-5: Teacher can delete or unpublish a created assignment and have the option to edit an assignment.                            : Teacher can edit or delete an assignment.
- TASUB-6: Teacher can click on an assignment see which students have submitted and which haven't.                                    : Sees classlist completion of an assignment similar to quizzes view.
- TASUB-7: Teacher can download if a submission has been made from the student.                                                       : Teacher can see student completed assignment and next to completion status is a download link for the submission.
- TASUB-8: Have a fuzzy search bar for assignments to be filtered based on name, status of assignment and due date.                   : ALL USERS can search and filter assignments.

- FAILURE CASE - Teacher can't create an assignment or assign problems from the question bank.

## Calendar - Kevin Martinez

- DATE-7: Allow students to navigate directly to a quiz from the calendar.                                                            : Users can click on the quiz and be taken to it from the calendar.    
- DATE-8: If a day has more than 2 assignments the student should be able to click on that day to view full list of assignments.      : User can click on a day that has more than two assignments to see list of all other assignments and quizzes.
- DATE-9: There is a filter bar that allows student to sort by class and assignment/quiz.                                             : User can sort based on course and assignment/quiz and calendar dynamically changes.   

- FAILURE CASE - Users can't access calendar or calendar does display assignments or quizzes based on course for the user.

## Statistics - Brian Cazares

- STATS-6: Implement reusable statistic for tracking time spent per question for a quiz.                                              : Time spent answering each question is recorded and can be seen on stats page for a given quiz.
- STATS-9: Add a filter to the quizzes stat section to filter based on name of quiz or if the quiz is open/closed.                    : User can sort quizzes based on name and status of quiz. 


- FAILURE CASE - Users can't see statistics on dashboard for each course.

## Teacher - /{course_id}/Quiz Page - Hammy Siddiqui

- TQUIZ-10: When a teacher views the quiz completion, they can navigate to see the results of the students quiz.                       : Teacher can see the page the student sees when submitting a quiz displaying overall grade, and what answers are right or wrong. 
- TSQUIZ-5: Have a fuzzy search bar for quizzes to be filtered based on name, status of quiz, number of attempts(for student) and due date.      : ALL USERS can search and filter quizzes.

- FAILURE CASE - Teacher can't create a quiz or see how many students have completed the quiz.


Depends on: Demo 1, Demo 2, and Demo 3 functionality, existing page layouts and navigation, assignment and quiz functionality, question attempts and feedback, student resource storage, and a working database for performance testing.

##### Section 2

### Demo 1 : Why this order?

The requirements for Demo 1 allow for basic workflow for a user possible. Meaning a user can access Mira, log in or create an account, see their overall dashboard and all their courses their enrolled in or created. Course creation is allowed only for teachers which they can assign students to. Once a course is created and a teacher views it they should see multiple pages. There would be a seperate pages for assignments and quizzes to be able to create, assign and complete. Students should be able to access these pages and complete assignments as well as quizzes which should automatically grade upon submission. A question bank is for teachers only and helps them to create assignments and quizzes based off a predetermined set of questions and answers they can choose from. For quizzes, an auto-grader feature exists to automatically grade a quiz for a student upon submission. A classlist is available to show all students and teachers in that class with a contact email showing for the teacher. Users should have a grades page as well where they can see their grades for an assignment. These requirements are to be implemented first since they establish the basic classroom workflow that future demos will depend on to be implemented. With user accounts being created and courses it allows for Demo 2 to expand Mira with statistics for a course, additional user type known as a grader and password recovery for teachers and graders.

### Demo 2 : Why this order?

Demo 2 focuses on expanding from Demo 1 and adding more to the users experience by adding statistics, a grader role, password recovery, along with the mailpit. Statistics depend on a existing course, student, assignments, quizzes, and grades which should be implemented from Demo 1. It allows for a teacher or student to get a better idea of how a student is progressing in the course. With this the grader will also provide the assignments to be graded and make comments on a students submission. However graders should not have the same permissions as a teacher. Which is why another important feature in Demo 2 is password recovery. Which allows teachers and graders to reset their password if they forget it at login. The users will receive an email with a token in the url of the of the password reset link to make it so no random user can reset another users password. The Mailpit feature will be implemented to handle these password recovery emails along with any future potential email features to be added into Mira for Demo 3.

### Demo 3 : Why this order?

Demo 3 focuses on expanding from features from both Demo 1 and 2 by improving communication and organization for users with notifications, discussions, and calender. The notifications will allow users to see feedback, grades, and any updates the teacher would want the class to know. Notifications expand on the Mailpit requirement from demo 2 since notifications be viewed from the email as well as Mira. Discussion boards are a way for teachers and students to discuss without having the grader be able to view this page. And the calender feature allows for students primarily but teachers as well to manage coursework and deadlines. These features are scheduled now since they need features from both demo 1 and 2 such as courses, assignments, grades, account, and the mailpit. Once all features from Demo 1,2, and 3 are complete Demo 4 can focus on improving overall user experience and ensuring Mira is efficient. 

### Demo 4 : Why this order?

As mentioned previously in Demo 3, Demo 4 focuses heavily on performance, appearance, and adding resources for students in need. UI & Refinement focuses primarily on making sure Mira is consistent across all pages for all users, as well as adding more options for organization with courses having a color assigned to them and having different themes like dark mode or light mode. Along with this student resources are added to provide more to the student who is need or wants to get ahead. With the textbook from the course being provided to the student and hints on quizzes if a student is seen struggling for 3 attempts. Lastly, Demo 4 will have performance testing implemented as well to have Mira handle large amounts of data like users, assignments, grade, etc. Having databases update in a timely manner along with students grades being updated as soon as possible for the student to view. These requirements were scheduled lastly since they build upon existing functionality primarily courses but Mira as a whole. 

# Dependencies for all 4 Demos -

Demo 1 must establish the database, user accounts, authentication, teacher and student roles, course creation, enrollment, dashboards, assignments, quizzes, question bank, and grading functionality.

Demo 2 depends on these features to calculate statistics, implement grader permissions, and provide password recovery through Mailpit.

Demo 3 depends on the existing accounts, course enrollment, assignments, quizzes, grading, feedback, role permissions, and email functionality to support notifications, discussions, and the calendar.

Demo 4 depends on the functionality and pages established in the previous demos to improve navigation, provide student resources, and measure database and application performance.

# Risk - 

The riskiest work is definitely the Question Bank. Since teachers are not allowed to create their own questions from scratch they need to use the provided question types from the question bank when creating a quiz or assignment. Because of this being so crucial it needs to the most time and attention. Since without being able to create quizzes or assignments students can't receive or graders or have later features be able to work correctly. 

# Client Value -

The client will want to see successful course creation along with assigning students to the course, adding new assignments / quizzes, along with able to set a grade for an assignment and check on students. As well as for the other user students they should be able to login, view their courses, and download assignments, submit quizzes, and view current grades for the course. These features will be demonstrated during Demo 1, allowing the client to see the core functionality of Mira that later Demo's will be based off of. 

# Capacity -

Each week varies for team member and scheduled availability. Team members are made aware of tasks at start of week and communicate if they have time that week or not to complete all given requirements. Because each week varies an arithmetic cannot be provided. 

##### Section 3 - From Most important to what moves out first

### Demo 1 :

Overall Dashboard - Most Important to be implemented first
Account Creation Page
Accounts
Login Page
Home Page
Landing Page
Teacher & Student Dashboard
Course creation
Question Bank
Teacher Quiz
Student Quiz
Auto-Grader
Teacher Assignments / Submission
Students Assignments / Submission
Overall Grades
Overall Classlist
Shared / Public Components - Moved out first

### Demo 2 :

Forgot Password Page - Most Important to be implemented first
Reset Password Page
Grader Role
Statistics - Moved out first

### Demo 3 :

Notifications - Most Important to be implemented first
Discussion Board
Calender - Moved out first

### Demo 4 :

Student Resources - Most Important to be implemented first
UI & Refinement
Performance Testing - Moved out first


# FOR ANY REQUIREMENT TO BE DROPPED OR DEFERRED MUST CONSULT GROUP AS A WHOLE THROUGH DISCORD; PROJECT MANAGER WILL DECIDE WHO TO DEFER TO OR WHAT DEMO TO PUSH REQUIREMENT ONTO # #


