from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from io import StringIO
from django.core.management import call_command
from autograder.grader import grade_answer

from assessments.models import Assignment
from quizzes.models import Quiz, QuizQuestion
from courses .models import Course
from .models import (
    QuestionTemplate,
    TemplateVariation,
    AssignmentQuestion,
)

class QuestionsBankAccessTests(TestCase):
    def setUp(self):
        User = get_user_model()

        # teacher creation for testing
        self.teacher_a = User.objects.create_user(
            email="teachera@example.com",
            password="TestPass123",
            role="teacher",
        )

        self.teacher_b = User.objects.create_user(
            email="teacherb@example.com",
            password="TestPass123",
            role="teacher",
        )

        # student creation for testing
        self.student = User.objects.create_user(
            email="student@example.com",
            password="TestPass123",
            role="student",
        )

        # courses for teacher A and B
        self.course_a = Course.objects.create(
            name="Course A",
            teacher=self.teacher_a,
        )

        self.course_b = Course.objects.create(
            name="Course B",
            teacher=self.teacher_b,
        )

        # question template
        self.template = QuestionTemplate.objects.create(
            course=self.course_a,
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Mathematics",
            unit="Unit 1",
            topic="Algebra 1",
            formula={
                "prompt": "Solve: What is {x} + {y}"
            },
            answer_template={
                "operation": "add"
            },
            difficulty="easy",
        )

    def test_course_teacher_can_access(self):
        # Teacher A Login
        self.client.force_login(self.teacher_a)

        # Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        # HTTP GET request 200 OK
        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "Algebra 1")

    def test_other_teacher_cannot_access_course(self):
        # Teacher B Login
        self.client.force_login(self.teacher_b)

        # Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        # HTTP GET request 404 - NO ACCESS
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_access_course(self):
        # Student Login
        self.client.force_login(self.student)

        # Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        # HTTP GET request 404 - NO ACCESS
        self.assertEqual(response.status_code, 404)

    def test_logged_out_user_redirected(self):
        # Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        # HTTP GET request 302 - REDIRECT TO LOGIN
        self.assertEqual(response.status_code, 302)

    def test_shared_tempalte_visible_to_other_courses(self):
        # Teacher B Login
        self.client.force_login(self.teacher_b)

        # Build question bank URL for course B
        url = reverse('question_bank:list', args=[self.course_b.id])

        response = self.client.get(url)

        # HTTP GET request 200 OK
        self.assertEqual(response.status_code, 200)

        # Shared template from course A should be visible in course B
        self.assertContains(response, "Algebra 1")

    def test_example_question_and_answer_displayed(self):
        # Create a variation for addition template
        TemplateVariation.objects.create(
            question_template=self.template,
            parameters={"x": 5, "y": 3},
            rendered_question="Solve: What is 3 + 5?",
            correct_answer="8"
        )

        # Login as course teacher
        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id]
        )

        response = self.client.get(url)

        # Check if example question appears
        self.assertContains(response, "What is 3 + 5?")

        #Check if answer section appears
        self.assertContains(response, "Correct Answer")
        self.assertContains(response, "8")

    def test_subject_filter_and_sort(self):
        # Create a Science template
        QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Science",
            unit="Unit 2",
            topic="Gravity",
            formula={},
            answer_template={},
            difficulty="medium"
        )

        # Create an Art template
        QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Art",
            unit="Unit 1",
            topic="Drawing",
            formula={},
            answer_template={},
            difficulty="easy"
        )

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id]
        )

        # Test - Filter to Science
        response = self.client.get(
            url,
            {"subject": "Science"}
        )

        # Get the topics actually returned by the database
        topics = list(
            response.context["templates"].values_list(
                "topic",
                flat=True
            )
        )

        # Only the Science question should be returned
        self.assertEqual(topics, ["Gravity"])

        # Test - Sort subjects A-Z
        response = self.client.get(
            url,
            {"sort": "subject"}
        )

        subjects = list(
            response.context["templates"].values_list(
                "subject",
                flat=True
            )
        )

        self.assertEqual(
                subjects,
                ["Art", "Mathematics", "Science"]
            )

        # Test - Sort subjects Z-A
        response = self.client.get(
            url,
            {"sort": "subject_desc"}
        )

        subjects = list(
            response.context["templates"].values_list(
                "subject",
                flat=True
            )
        )

        self.assertEqual(
            subjects,
            ["Science", "Mathematics", "Art"]
        )

    def test_topic_unit_difficulty_and_problem_type_filters(self):
        # Create two question templates specifically for this test.
        first = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Audit Subject",
            unit="Unit 7",
            topic="Audit Fractions",
            difficulty="easy",
            formula={},
            answer_template={},
        )

        second = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.TRUE_FALSE,
            subject="Audit Subject",
            unit="Unit 8",
            topic="Audit Equations",
            difficulty="hard",
            formula={},
            answer_template={},
        )

        # Log in as the teacher who owns this course.
        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        # Each entry contains a filter and its expected template.
        cases = [
            (
                "topic",
                {"topic": "Audit Fractions"},
                first.id,
            ),
            (
                "unit",
                {"unit": "Unit 8"},
                second.id,
            ),
            (
                "difficulty",
                {"difficulty": "easy"},
                first.id,
            ),
            (
                "problem_type",
                {
                    "problem_type":
                        QuestionTemplate.ProblemType.TRUE_FALSE
                },
                second.id,
            ),
            (
                "combined filters",
                {
                    "unit": "Unit 7",
                    "difficulty": "easy",
                    "problem_type":
                        QuestionTemplate.ProblemType.ARITHMETIC,
                },
                first.id,
            ),
        ]

        # Run the same verification for every filter scenario.
        for name, filters, expected_id in cases:

            with self.subTest(filter=name):

                # Restrict the search to our two test records.
                parameters = {
                    "subject": "Audit Subject",
                    **filters,
                }

                response = self.client.get(
                    url,
                    parameters,
                )

                self.assertEqual(response.status_code, 200)

                # Retrieve the IDs returned by the Question Bank.
                actual_ids = list(
                    response.context["templates"].values_list(
                        "id",
                        flat=True,
                    )
                )

                # Only the expected question should be returned.
                self.assertEqual(
                    actual_ids,
                    [expected_id],
                )


    def test_template_can_be_added_to_assignment(self):
        # create assignment in Course A
        assignment = Assignment.objects.create(
            course=self.course_a,
            title="Chapter 1 Homework",
            description="Practice linear equations.",
            status=Assignment.Status.DRAFT,
        )

        # selects a template question
        AssignmentQuestion.objects.create(
            assignment=assignment,
            question_template=self.template,
        )

        # verify the assignment has a questiontemplate
        self.assertEqual(
            assignment.selected_questions.count(),
            1,
        )

        #verifies the correct template
        selected = assignment.selected_questions.first()

        self.assertEqual(
            selected.question_template,
            self.template,
        )

    def test_cannot_add_question_to_published_assignment(self):

        assignment = Assignment.objects.create(
            course=self.course_a,
            title="Published Algebra Homework",
            status=Assignment.Status.PUBLISHED,
        )

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.post(
            url,
            {
                "assignment_id": assignment.id,
                "question_template_id": self.template.id,
            }
        )

        # Published assignments should not be editable
        self.assertEqual(response.status_code, 404)

        # No question should have been added
        self.assertEqual(
            AssignmentQuestion.objects.filter(
                assignment=assignment
            ).count(),
            0
        )

    def test_other_teacher_cannot_add_question(self):

        assignment = Assignment.objects.create(
            course=self.course_a,
            title="Teacher A Homework",
            status=Assignment.Status.DRAFT,
        )

        # Log in as a different teacher
        self.client.force_login(self.teacher_b)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.post(
            url,
            {
                "assignment_id": assignment.id,
                "question_template_id": self.template.id,
            }
        )

        self.assertEqual(response.status_code, 404)

        self.assertEqual(
            AssignmentQuestion.objects.filter(
                assignment=assignment
            ).count(),
            0
        )

    def test_teacher_can_open_create_assignment_page(self):

        # Log in as a teacher
        self.client.force_login(self.teacher_a)

        # Find the Create Assignment URL
        url = reverse(
            "question_bank:create_assignment",
            args=[self.course_a.id],
        )

        # Opening the page
        response = self.client.get(url)

        # Check for successful page load
        self.assertEqual(response.status_code, 200)

        # Make sure the correct HTML template is used
        self.assertTemplateUsed(
            response,
            "question_bank/create_assignment.html",
        )

    def test_other_teacher_cannot_create_assignment(self):

        # Log in as Teacher B
        self.client.force_login(self.teacher_b)

        # Try to create an assignment in Teacher A course
        url = reverse(
            "question_bank:create_assignment",
            args=[self.course_a.id],
        )

        response = self.client.post(
            url,
            {
                "title": "Unauthorized Homework",
                "description": "This should not be saved.",
                "points_possible": 100,
                "due_at": "",
                "question_templates": [self.template.id],
            },
        )

        # Teacher B - access denied
        self.assertEqual(response.status_code, 404)

        # Verify the assignment was not created
        self.assertFalse(
            Assignment.objects.filter(
                course=self.course_a,
                title="Unauthorized Homework",
            ).exists()
        )

    def test_cannot_create_assignment_without_questions(self):

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:create_assignment",
            args=[self.course_a.id],
        )

        response = self.client.post(
            url,
            {
                "title": "Empty Homework",
                "description": "No questions selected.",
                "points_possible": 100,
                "due_at": "",
                "question_templates": [],
            },
        )

        # Invalid form should display again
        self.assertEqual(response.status_code, 200)

        # An assignment should not have been created
        self.assertFalse(
            Assignment.objects.filter(
                course=self.course_a,
                title="Empty Homework",
            ).exists()
        )

    # KAN-359: Find a topic with a spelling mistake - Fuzzy
    def test_fuzzy_search_finds_misspelled_topic(self):
        QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Mathematics",
            unit="Unit 2",
            topic="Geometry",
            difficulty="easy",
        )

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.get(
            url,
            {"search": "algbera"},
        )

        self.assertEqual(response.status_code, 200)

        topics = list(
            response.context["templates"].values_list(
                "topic", flat=True
            )
        )

        # The typo should still find Algebra but not Geometry
        self.assertEqual(topics, ["Algebra 1"])

        # The search field should be displayed
        self.assertContains(response, 'name="search"')

    # KAN-359: Find a subject with a spelling mistake - Fuzzy #2
    def test_fuzzy_search_finds_misspelled_subject(self):
        QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Science",
            unit="Unit 2",
            topic="Gravity",
            difficulty="medium",
        )

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.get(
            url,
            {"search": "mathemattics"},
        )

        topics = list(
            response.context["templates"].values_list(
                "topic", flat=True
            )
        )

        # Misspelled Mathematics should match Algebra 1
        self.assertEqual(topics, ["Algebra 1"])

    # KAN-359: Fuzzy search works with existing filters
    def test_fuzzy_search_combines_with_filters(self):
        QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Mathematics",
            unit="Unit 2",
            topic="Algebra 3",
            difficulty="hard",
        )

        QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Science",
            unit="Unit 2",
            topic="Algebra 2",
            difficulty="hard",
        )

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.get(
            url,
            {
                "search": "algbera",
                "subject": "Mathematics",
                "sort": "topic",
            },
        )

        topics = list(
            response.context["templates"].values_list(
                "topic", flat=True
            )
        )

        # Science is excluded by the subject filter - Matching Mathematics topics remain sorted
        self.assertEqual(
            topics,
            ["Algebra 1", "Algebra 3"],
        )

    # KAN-359: Unrelated searches return no templates
    def test_fuzzy_search_no_matches(self):
        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.get(
            url,
            {"search": "zzzx"},
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["templates"].count(),
            0,
        )

        self.assertContains(
            response,
            "No question templates match your search criteria.",
        )

    # KAN-341: Verify shared course navigation
    def test_question_bank_uses_course_navigation(self):
        # Log in as teacher who owns the Course
        self.client.force_login(self.teacher_a)

        # Open the course Question Bank
        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.get(url)

        # The page should loads successfully
        self.assertEqual(response.status_code, 200)

        # Bootstrap nav appears
        self.assertContains(
            response,
            'class="nav nav-tabs fs-5"'
        )

        # Check that nav uses the current course
        self.assertContains(
            response,
            reverse("course_detail", args=[self.course_a.id])
        )

        self.assertContains(
            response,
            reverse("classlist", args=[self.course_a.id])
        )

        self.assertContains(
            response,
            reverse("assignment_list", args=[self.course_a.id])
        )

        # Verify the navigation appears above the page heading
        html = response.content.decode()

        navigation_position = html.index(
            'class="nav nav-tabs fs-5"'
        )

        heading_position = html.index(
            '<h1 class="h3">Question Bank</h1>'
        )

        self.assertLess(navigation_position, heading_position)

    # KAN-359: Verify simplified search interface - made fuzzy search obvious for Demo
    def test_search_field_has_simple_label(self):
        # Log in as the course teacher
        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.get(url)

        # The page should load successfully
        self.assertEqual(response.status_code, 200)

        # The search input should still exist
        self.assertContains(response, 'name="search"')

        # The noticeable fuzzy search explanation is removed
        self.assertNotContains(response, "Fuzzy Search")

        self.assertNotContains(
            response,
            "Search even if you make a small spelling mistake."
        )

    def test_difficulty_sort_uses_educational_order(self):
        # Create records in a deliberately mixed order.
        for difficulty in ["hard", "easy", "medium"]:
            QuestionTemplate.objects.create(
                problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
                subject="Difficulty Sort Audit",
                unit="Unit 1",
                topic="Sorting Test",
                difficulty=difficulty,
                formula={},
                answer_template={},
            )

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        response = self.client.get(
            url,
            {
                "subject": "Difficulty Sort Audit",
                "sort": "difficulty",
            },
        )

        difficulties = list(
            response.context["templates"].values_list(
                "difficulty",
                flat=True
            )
        )

        self.assertEqual(
            difficulties,
            ["easy", "medium", "hard"]
        )
    def test_teacher_adds_question_to_draft_assignment_once(self):
        assignment = Assignment.objects.create(
            course=self.course_a,
            title="Integration Test Assignment",
            status=Assignment.Status.DRAFT,
        )

        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        form_data = {
            "assignment_id": str(assignment.id),
            "question_template_id": str(self.template.id),
        }

        # First submission: attach the question
        response = self.client.post(url, form_data)

        self.assertRedirects(response, url)

        # Second submission: attempt to add it again
        response = self.client.post(url, form_data)

        self.assertRedirects(response, url)

        # The assignment must contain exactly one copy
        self.assertEqual(
            AssignmentQuestion.objects.filter(
                assignment=assignment,
                question_template=self.template,
            ).count(),
            1,
        )

    # KAN-290: Teacher add a Question Bank template to a draft quiz
    def test_teacher_adds_question_to_draft_quiz(self):

        # Create a variation for our existing question template
        variation = TemplateVariation.objects.create(
            question_template=self.template,
            rendered_question="What is 3 + 5?",
            parameters={"x": 3, "y": 5},
            correct_answer={"value": 8},
        )

        # Create a draft quiz belonging to Teacher A's course
        quiz = Quiz.objects.create(
            course=self.course_a,
            title="Algebra Practice Quiz",
            status=Quiz.Status.DRAFT,
        )

        # Log in as Teacher A
        self.client.force_login(self.teacher_a)

        # Find the Question Bank page
        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        # Select the quiz and clicking Add to Quiz
        response = self.client.post(
            url,
            {
                "quiz_id": str(quiz.id),
                "question_template_id": str(self.template.id),
            },
        )

        # Verify that the teacher returns to Question Bank page after adding the question
        self.assertRedirects(response, url)

        # Verify that exactly one question was added
        self.assertEqual(
            QuizQuestion.objects.filter(quiz=quiz).count(),
            1,
        )

        # Retrieve the question that was added
        saved_question = QuizQuestion.objects.get(quiz=quiz)

        # Verify that it uses the correct template and variation
        self.assertEqual(
            saved_question.question_template,
            self.template,
        )

        self.assertEqual(
            saved_question.template_variation,
            variation,
        )

        # Verify this is the first question in the quiz
        self.assertEqual(saved_question.position, 1)


    # KAN-290: Prevent dupe question add
    def test_teacher_cannot_add_duplicate_question_to_quiz(self):

        # Create a variation for the existing question template
        variation = TemplateVariation.objects.create(
            question_template=self.template,
            rendered_question="What is 3 + 5?",
            parameters={"x": 3, "y": 5},
            correct_answer={"value": 8},
        )

        # Create a draft quiz for Teacher A's course
        quiz = Quiz.objects.create(
            course=self.course_a,
            title="Duplicate Protection Quiz",
            status=Quiz.Status.DRAFT,
        )

        # Log in as Teacher A
        self.client.force_login(self.teacher_a)

        # Find the Question Bank URL
        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        # Form data used to add the question
        form_data = {
            "quiz_id": str(quiz.id),
            "question_template_id": str(self.template.id),
        }

        # First attempt - add the question successfully
        first_response = self.client.post(url, form_data)

        self.assertRedirects(first_response, url)

        # Second attempt - try to add the SAME question again
        second_response = self.client.post(
            url,
            form_data,
            follow=True,
        )

        # Verify the duplicate warning appears
        self.assertContains(
            second_response,
            "This question is already in the selected quiz.",
        )

        # Verify the quiz contains exactly one question
        self.assertEqual(
            QuizQuestion.objects.filter(
                quiz=quiz,
                question_template=self.template,
            ).count(),
            1,
        )

        # Verify the original question still uses its variation
        saved_question = QuizQuestion.objects.get(
            quiz=quiz,
            question_template=self.template,
        )

        self.assertEqual(
            saved_question.template_variation,
            variation,
        )

    # KAN-290: Published quizzes cannot receive new questions
    def test_teacher_cannot_add_question_to_published_quiz(self):

        # Create a published quiz in Teacher A's course
        quiz = Quiz.objects.create(
            course=self.course_a,
            title="Published Algebra Quiz",
            status=Quiz.Status.PUBLISHED,
        )

        # Log in as the teacher who owns the course
        self.client.force_login(self.teacher_a)

        # Find the Question Bank URL
        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        # Try to add a question to the published quiz
        response = self.client.post(
            url,
            {
                "quiz_id": str(quiz.id),
                "question_template_id": str(self.template.id),
            },
        )

        # The request should be rejected with HTTP 404
        self.assertEqual(response.status_code, 404)

        # Verify that no question was added to the quiz
        self.assertEqual(
            QuizQuestion.objects.filter(quiz=quiz).count(),
            0,
        )

    # KAN-290: Invalid quiz or template IDs must be rejected
    def test_invalid_quiz_or_question_selection(self):

        # Create a valid draft quiz
        quiz = Quiz.objects.create(
            course=self.course_a,
            title="Invalid Selection Test Quiz",
            status=Quiz.Status.DRAFT,
        )

        # Log in as Teacher A
        self.client.force_login(self.teacher_a)

        # Get the Question Bank URL
        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        # The quiz ID is not a number
        response = self.client.post(
            url,
            {
                "quiz_id": "invalid",
                "question_template_id": str(self.template.id),
            },
        )

        # Invalid text IDs should redirect back to Question Bank
        self.assertRedirects(response, url)

        # The question template ID is not a number
        response = self.client.post(
            url,
            {
                "quiz_id": str(quiz.id),
                "question_template_id": "invalid",
            },
        )

        self.assertRedirects(response, url)

        # The quiz ID is numeric but does not exist
        response = self.client.post(
            url,
            {
                "quiz_id": "999999",
                "question_template_id": str(self.template.id),
            },
        )

        # A nonexistent quiz should return HTTP 404
        self.assertEqual(response.status_code, 404)

        # The template ID is numeric but does not exist
        response = self.client.post(
            url,
            {
                "quiz_id": str(quiz.id),
                "question_template_id": "999999",
            },
        )

        # A nonexistent template should return HTTP 404
        self.assertEqual(response.status_code, 404)

        # No invalid submission should have created a quiz question
        self.assertEqual(
            QuizQuestion.objects.filter(quiz=quiz).count(),
            0,
        )

    # KAN-290: Unauthorized users cannot add questions to quizzes
    def test_unauthorized_users_cannot_add_question_to_quiz(self):

        # Create a draft quiz belonging to Teacher A's course
        quiz = Quiz.objects.create(
            course=self.course_a,
            title="Protected Algebra Quiz",
            status=Quiz.Status.DRAFT,
        )

        # Get the Question Bank URL for Course A
        url = reverse(
            "question_bank:list",
            args=[self.course_a.id],
        )

        # Data that an unauthorized user might submit
        form_data = {
            "quiz_id": str(quiz.id),
            "question_template_id": str(self.template.id),
        }

        # Teacher B tries to add a question to Course A
        self.client.force_login(self.teacher_b)

        response = self.client.post(url, form_data)

        # Teacher B does not own Course A, so access is denied
        self.assertEqual(response.status_code, 404)

        # Verify that no question was added
        self.assertEqual(
            QuizQuestion.objects.filter(quiz=quiz).count(),
            0,
        )

        # A student tries to add a question to Course A
        self.client.force_login(self.student)

        response = self.client.post(url, form_data)

        # Students cannot modify Question Bank quizzes
        self.assertEqual(response.status_code, 404)

        # Verify that the quiz is still unchanged
        self.assertEqual(
            QuizQuestion.objects.filter(quiz=quiz).count(),
            0,
        )

class ManualReviewQuestionTests(TestCase):

    def test_fill_in_blank_question_can_be_saved(self):
        # Create a fill-in-the-blank question template
        template = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.FILL_IN_BLANK,
            subject="Mathematics",
            unit="Algebra",
            topic="Explain Your Answer",
        )

        # Create a question variation
        variation = TemplateVariation.objects.create(
            question_template=template,
            rendered_question="Explain why 7 + 5 equals 12.",
            correct_answer={},
        )

        # Retrieve the saved question from the database
        saved_template = QuestionTemplate.objects.get(
            id=template.id
        )

        # Verify its question type
        self.assertEqual(
            saved_template.problem_type,
            "fill_in_blank"
        )

        # Verify its display label
        self.assertEqual(
            saved_template.get_problem_type_display(),
            "Fill in the Blank"
        )

        # Verify it does not require an automatic answer key
        self.assertEqual(
            variation.correct_answer,
            {}
        )

# KAN-288: Question Bank Answer Preview Tests
class AnswerPreviewTests(TestCase):

    def create_variation(self, problem_type, answer):
        # Create a sample question template
        template = QuestionTemplate.objects.create(
            problem_type=problem_type,
            subject="College Algebra",
            unit="1.1",
            topic="Test Question",
        )

        # Create a question variation with a saved answer
        variation = TemplateVariation.objects.create(
            question_template=template,
            parameters={},
            correct_answer=answer,
            rendered_question="Example question",
        )

        return variation

    def test_arithmetic_answer(self):
        # Arithmetic answer stored using "value"
        variation = self.create_variation(
            "arithmetic",
            {"value": 11}
        )

        self.assertEqual(variation.rendered_answer, "11")

    def test_multiple_choice_answer(self):
        # Multiple-choice answer stored using "ans"
        variation = self.create_variation(
            "multiple_choice",
            {"ans": "B"}
        )

        self.assertEqual(variation.rendered_answer, "B")

    def test_true_false_answer(self):
        # Boolean answers should display correctly
        variation = self.create_variation(
            "true_false",
            {"ans": False}
        )

        self.assertEqual(variation.rendered_answer, "False")

    def test_short_answer(self):
        # Short Answer should display the saved correct answer
        variation = self.create_variation(
            "short_answer",
            {"value": "repeating"}
        )

        self.assertEqual(
            variation.rendered_answer,
            "repeating"
        )

    def test_fill_in_blank_answer(self):
        # Fill in the Blank should also display its answer
        variation = self.create_variation(
            "fill_in_blank",
            {"value": "repeating"}
        )

        self.assertEqual(
            variation.rendered_answer,
            "repeating"
        )

    def test_integer_answer(self):
        # Older questions may store answers directly as numbers
        variation = self.create_variation(
            "short_answer",
            8
        )

        self.assertEqual(variation.rendered_answer, "8")

    def test_missing_answer(self):
        # A missing answer should show a helpful message
        variation = self.create_variation(
            "arithmetic",
            {}
        )

        self.assertEqual(
            variation.rendered_answer,
            "Answer unavailable"
        )

    def test_empty_answer(self):
        # An empty answer should also be handled
        variation = self.create_variation(
            "arithmetic",
            {"value": ""}
        )

        self.assertEqual(
            variation.rendered_answer,
            "Answer unavailable"
        )

class CollegeAlgebraSeedTests(TestCase):

    def setUp(self):
        # Adding Q1 to the test database
        call_command(
            "seed_college_algebra",
            stdout=StringIO()
        )

        # Find question by the identifier
        self.template = QuestionTemplate.objects.get(
            source_reference__question_id="CA-MC-01"
        )

        # Get its saved question variation
        self.variation = self.template.variations.get()

    def test_question_and_answer_are_saved(self):
        # Check the question type
        self.assertEqual(
            self.template.problem_type,
            "multiple_choice"
        )

        # Check the correct answer
        self.assertEqual(
            self.variation.correct_answer,
            {"ans": "B"}
        )

        # Check the four choices
        choices = self.variation.parameters["choices"]
        self.assertEqual(len(choices), 4)

    def test_textbook_reference_and_hint(self):
        # Check for the textbook info
        source = self.template.source_reference

        self.assertEqual(source["textbook"], "college_algebra")
        self.assertEqual(source["chapter"], 2)
        self.assertEqual(source["section"], "2.2")
        self.assertEqual(source["pdf_page"], 103)
        self.assertEqual(source["printed_page"], 87)

        # Check that hints exists
        self.assertIn(
            "subtracting 7",
            self.template.hint
        )

    def test_running_seeder_twice_avoids_duplicates(self):
        # Run the command a second time
        call_command(
            "seed_college_algebra",
            stdout=StringIO()
        )

        # There should still be only one MC-01 template
        matching_templates = QuestionTemplate.objects.filter(
            source_reference__question_id="CA-MC-01"
        )

        self.assertEqual(matching_templates.count(), 1)

        # The template should still have one variation
        self.assertEqual(
            self.template.variations.count(),
            1
        )

    def test_autograder_checks_answers(self):
        # Correct answer B should pass
        correct_result = grade_answer(
            self.template.problem_type,
            self.variation.correct_answer,
            "B"
        )

        self.assertTrue(correct_result)

        # Incorrect answer A should fail
        incorrect_result = grade_answer(
            self.template.problem_type,
            self.variation.correct_answer,
            "A"
        )

        self.assertFalse(incorrect_result)

    def test_all_twenty_questions_have_required_information(self):
        # All question types and their ID prefixes
        question_types = {
            "MC": QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
            "TF": QuestionTemplate.ProblemType.TRUE_FALSE,
            "AR": QuestionTemplate.ProblemType.ARITHMETIC,
            "FB": QuestionTemplate.ProblemType.FILL_IN_BLANK,
        }

        # Find the College Algebra questions
        questions = QuestionTemplate.objects.filter(
            source_reference__question_id__startswith="CA-"
        )

        # There should be exactly 20 questions
        self.assertEqual(questions.count(), 20)

        # Check the five questions per category
        for prefix, expected_type in question_types.items():

            for number in range(1, 6):

                question_id = f"CA-{prefix}-{number:02d}"

                with self.subTest(question_id=question_id):

                    # Make sure this question exists only once
                    matching = questions.filter(
                        source_reference__question_id=question_id
                    )

                    self.assertEqual(matching.count(), 1)

                    template = matching.get()

                    # Verify the question type
                    self.assertEqual(
                        template.problem_type,
                        expected_type
                    )

                    # Verify textbook information
                    source = template.source_reference

                    self.assertEqual(
                        source["textbook"],
                        "college_algebra"
                    )

                    self.assertTrue(source.get("section"))
                    self.assertGreater(source["pdf_page"], 0)
                    self.assertGreater(source["printed_page"], 0)

                    # Every question needs an instructional hint
                    self.assertTrue(template.hint.strip())

                    # Every question must have one variation
                    self.assertEqual(
                        template.variations.count(),
                        1
                    )

                    # The variation must contain question text
                    variation = template.variations.first()

                    self.assertTrue(
                        variation.rendered_question.strip()
                    )

    def test_all_twenty_answer_keys_and_grading(self):
        # Expected correct answers for the 20 questions
        expected_answers = {
            "CA-MC-01": {"ans": "B"},
            "CA-MC-02": {"ans": "A"},
            "CA-MC-03": {"ans": "B"},
            "CA-MC-04": {"ans": "B"},
            "CA-MC-05": {"ans": "A"},

            "CA-TF-01": {"ans": "True"},
            "CA-TF-02": {"ans": "False"},
            "CA-TF-03": {"ans": "False"},
            "CA-TF-04": {"ans": "True"},
            "CA-TF-05": {"ans": "False"},

            "CA-AR-01": {"value": 3},
            "CA-AR-02": {"value": 8},
            "CA-AR-03": {"value": 240},
            "CA-AR-04": {"value": 32},
            "CA-AR-05": {"value": 30},

            "CA-FB-01": {"value": "6"},
            "CA-FB-02": {"value": "4"},
            "CA-FB-03": {"value": "3"},
            "CA-FB-04": {"value": "+"},
            "CA-FB-05": {"value": "6"},
        }

        for question_id, expected_answer in expected_answers.items():

            with self.subTest(question_id=question_id):

                # Find the question and its variation
                template = QuestionTemplate.objects.get(
                    source_reference__question_id=question_id
                )

                variation = template.variations.get()

                # Verify that the answer key was saved
                self.assertEqual(
                    variation.correct_answer,
                    expected_answer
                )

                # Determine correct/incorrect student responses
                if template.problem_type == "multiple_choice":

                    correct_response = expected_answer["ans"]

                    if correct_response == "A":
                        wrong_response = "B"
                    else:
                        wrong_response = "A"

                elif template.problem_type == "true_false":

                    correct_response = expected_answer["ans"]

                    if correct_response == "True":
                        wrong_response = "False"
                    else:
                        wrong_response = "True"

                elif template.problem_type == "arithmetic":

                    correct_response = str(expected_answer["value"])
                    wrong_response = str(expected_answer["value"] + 1)

                else:
                    # Fill in the Blank requires manual teacher review
                    result = grade_answer(
                        template.problem_type,
                        variation.correct_answer,
                        expected_answer["value"]
                    )

                    self.assertIsNone(result)
                    continue

                # Automatically graded types - correct answer
                result = grade_answer(
                    template.problem_type,
                    variation.correct_answer,
                    correct_response
                )

                self.assertTrue(result)

                # Automatically graded types -incorrect answer
                result = grade_answer(
                    template.problem_type,
                    variation.correct_answer,
                    wrong_response
                )

                self.assertFalse(result)

    def test_college_algebra_difficulties(self):
        questions = QuestionTemplate.objects.filter(
            source_reference__question_id__startswith="CA-"
        )

        self.assertEqual(questions.count(), 20)

        self.assertEqual(
            questions.filter(difficulty="easy").count(),
            8
        )

        self.assertEqual(
            questions.filter(difficulty="medium").count(),
            8
        )

        self.assertEqual(
            questions.filter(difficulty="hard").count(),
            4
        )

    def test_difficulty_update_requires_flag(self):
        # CA-MC-05 should be Medium
        template = QuestionTemplate.objects.get(
            source_reference__question_id="CA-MC-05"
        )

        # Remember important information before making changes
        original_hint = template.hint
        original_source = template.source_reference.copy()
        original_answer = template.variations.get().correct_answer.copy()

        # Simulate manually changing its difficulty to Hard
        template.difficulty = QuestionTemplate.Difficulty.HARD
        template.save(update_fields=["difficulty"])

        # Run without the special flag
        call_command(
            "seed_college_algebra",
            stdout=StringIO()
        )

        template.refresh_from_db()

        # The manual difficulty should remain unchanged
        self.assertEqual(
            template.difficulty,
            QuestionTemplate.Difficulty.HARD
        )

        # Now run with the explicit update flag
        call_command(
            "seed_college_algebra",
            "--update-difficulties",
            stdout=StringIO()
        )

        template.refresh_from_db()

        # The expected Medium difficulty should be restored
        self.assertEqual(
            template.difficulty,
            QuestionTemplate.Difficulty.MEDIUM
        )

        # Other important information should not change
        self.assertEqual(template.hint, original_hint)
        self.assertEqual(template.source_reference, original_source)
        self.assertEqual(
            template.variations.get().correct_answer,
            original_answer
        )


    def test_math_display_information_is_saved(self):

        math_question_ids = ["CA-AR-04", "CA-FB-04"]

        for question_id in math_question_ids:

            with self.subTest(question_id=question_id):

                template = QuestionTemplate.objects.get(
                    source_reference__question_id=question_id
                )

                variation = template.variations.get()

                # Formatted text exists
                math_text = variation.parameters.get("math_question")

                self.assertIsNotNone(math_text)
                self.assertIn(r"\(", math_text)
                self.assertIn(r"\)", math_text)

                # Original question text is still stored separately
                self.assertTrue(variation.rendered_question)


    def test_math_display_update_requires_flag(self):

        template = QuestionTemplate.objects.get(
            source_reference__question_id="CA-AR-04"
        )

        variation = template.variations.get()

        original_math = variation.parameters["math_question"]
        original_question = variation.rendered_question
        original_answer = variation.correct_answer.copy()

        # Simulate an older variation without math formatting
        parameters = variation.parameters.copy()
        del parameters["math_question"]

        variation.parameters = parameters
        variation.save(update_fields=["parameters"])

        # Running without the flag must preserve existing data
        call_command(
            "seed_college_algebra",
            stdout=StringIO()
        )

        variation.refresh_from_db()

        self.assertNotIn(
            "math_question",
            variation.parameters
        )

        # Explicitly update the mathematical display
        call_command(
            "seed_college_algebra",
            "--update-math",
            stdout=StringIO()
        )

        variation.refresh_from_db()

        self.assertEqual(
            variation.parameters["math_question"],
            original_math
        )

        # Original question and answer must remain unchanged
        self.assertEqual(
            variation.rendered_question,
            original_question
        )

        self.assertEqual(
            variation.correct_answer,
            original_answer
        )


    def test_update_math_removes_obsolete_formatting(self):

        template = QuestionTemplate.objects.get(
            source_reference__question_id="CA-AR-03"
        )

        variation = template.variations.get()

        self.assertNotIn(
            "math_question",
            variation.parameters
        )

        # Remember the original parameters
        original_parameters = variation.parameters.copy()

        # Simulate the incorrect formatting we accidentally saved
        wrong_parameters = variation.parameters.copy()

        wrong_parameters["math_question"] = "Wrong question"
        wrong_parameters["math_choices"] = []
        wrong_parameters["math_answer"] = "Wrong answer"

        variation.parameters = wrong_parameters
        variation.save(update_fields=["parameters"])

        # Without the flag, the seeder must not modify the record
        call_command(
            "seed_college_algebra",
            stdout=StringIO()
        )

        variation.refresh_from_db()

        self.assertEqual(
            variation.parameters,
            wrong_parameters
        )

        # With the flag, the outdated formatting must be removed
        call_command(
            "seed_college_algebra",
            "--update-math",
            stdout=StringIO()
        )

        variation.refresh_from_db()

        # All original parameters must remain unchanged
        self.assertEqual(
            variation.parameters,
            original_parameters
        )


    def test_all_multiple_choice_math_formatting(self):

        expected = {
            "CA-MC-01": {
                "question": r"Solve \(3x+7=22\).",
                "choices": [
                    r"\(3\)", r"\(5\)", r"\(7\)", r"\(9\)"
                ],
                "answer": "B",
            },
            "CA-MC-02": {
                "question": r"What is \((4+3i)+(2-5i)\)?",
                "choices": [
                    r"\(6-2i\)", r"\(2+8i\)",
                    r"\(6+8i\)", r"\(2-2i\)"
                ],
                "answer": "A",
            },
            "CA-MC-03": {
                "question": (
                    r"If \(f(x)=2x^{2}-1\), what is \(f(3)\)?"
                ),
                "choices": [
                    r"\(14\)", r"\(17\)", r"\(18\)", r"\(19\)"
                ],
                "answer": "B",
            },
            "CA-MC-04": {
                "question": (
                    r"Which equation has a slope of \(-3\) "
                    r"and a \(y\)-intercept of \(4\)?"
                ),
                "choices": [
                    r"\(y=3x+4\)", r"\(y=-3x+4\)",
                    r"\(y=-3x-4\)", r"\(y=4x-3\)"
                ],
                "answer": "B",
            },
            "CA-MC-05": {
                "question": (
                    r"For \(f(x)=(x-2)^{2}+3\), what is the vertex?"
                ),
                "choices": [
                    r"\((2,3)\)", r"\((-2,3)\)",
                    r"\((2,-3)\)", r"\((-2,-3)\)"
                ],
                "answer": "A",
            },
        }

        for question_id, data in expected.items():

            with self.subTest(question_id=question_id):

                template = QuestionTemplate.objects.get(
                    source_reference__question_id=question_id
                )

                variation = template.variations.get()
                parameters = variation.parameters

                # Verify the formatted question belongs to this ID
                self.assertEqual(
                    parameters["math_question"],
                    data["question"]
                )

                # Verify all four formatted choices
                math_choices = parameters["math_choices"]

                self.assertEqual(
                    [c["value"] for c in math_choices],
                    ["A", "B", "C", "D"]
                )

                self.assertEqual(
                    [c["label"] for c in math_choices],
                    data["choices"]
                )

                # Verify the original grading answer
                self.assertEqual(
                    variation.correct_answer,
                    {"ans": data["answer"]}
                )

                # Verify the teacher's formatted answer preview
                correct_index = "ABCD".index(data["answer"])

                correct_choice = data["choices"][correct_index]

                self.assertEqual(
                    parameters["math_answer"],
                    f"{data['answer']}: {correct_choice}"
                )

    def test_all_true_false_math_formatting(self):

        expected = {
            "CA-TF-01": {
                "math_question": (
                    r"True or False: The interval \([2,\infty)\) "
                    r"includes the number \(2\)."
                ),
                "answer": "True",
            },
            "CA-TF-02": {
                "math_question": (
                    r"True or False: The domain of "
                    r"\(f(x)=\frac{1}{x-4}\) includes \(x=4\)."
                ),
                "answer": "False",
            },
            "CA-TF-03": {
                "math_question": (
                    r"True or False: For any two functions \(f\) and \(g\), "
                    r"\(f(g(x))\) always equals \(g(f(x))\)."
                ),
                "answer": "False",
            },
            "CA-TF-04": {
                "math_question": (
                    r"True or False: If \(f(-2)=0\) for a polynomial \(f\), "
                    r"then \((x+2)\) is a factor of \(f(x)\)."
                ),
                "answer": "True",
            },
            "CA-TF-05": {
                "math_question": (
                    r"True or False: \(\log_{2}(8)=4\)."
                ),
                "answer": "False",
            },
        }

        for question_id, data in expected.items():

            with self.subTest(question_id=question_id):

                template = QuestionTemplate.objects.get(
                    source_reference__question_id=question_id
                )

                variation = template.variations.get()
                parameters = variation.parameters

                # Verify the formatted statement
                self.assertEqual(
                    parameters["math_question"],
                    data["math_question"]
                )

                # The original grading answer must remain unchanged
                self.assertEqual(
                    variation.correct_answer,
                    {"ans": data["answer"]}
                )

                # True/False questions do not need formatted choices
                self.assertNotIn(
                    "math_choices",
                    parameters
                )

                # True/False answers already display as ordinary text
                self.assertNotIn(
                    "math_answer",
                    parameters
                )


    def test_all_arithmetic_math_formatting(self):

        expected = {
            "CA-AR-01": {
                "answer": 3,
                "math_question": (
                    r"Solve \(x^{2}-5x+6=0\). "
                    r"Enter the larger solution."
                ),
            },
            "CA-AR-02": {
                "answer": 8,
                "math_question": (
                    r"For \(f(x)=2x^{2}+1\), find the average rate "
                    r"of change from \(x=1\) to \(x=3\)."
                ),
            },
            "CA-AR-03": {
                "answer": 240,
                "math_question": None,
            },
            "CA-AR-04": {
                "answer": 32,
                "math_question": (
                    r"If \(f(t)=4(2^{t})\), what is \(f(3)\)?"
                ),
            },
            "CA-AR-05": {
                "answer": 30,
                "math_question": None,
            },
        }

        for question_id, data in expected.items():

            with self.subTest(question_id=question_id):

                template = QuestionTemplate.objects.get(
                    source_reference__question_id=question_id
                )

                variation = template.variations.get()
                parameters = variation.parameters

                # Verify the original grading answer
                self.assertEqual(
                    variation.correct_answer,
                    {"value": data["answer"]}
                )

                # Verify mathematical display when needed
                if data["math_question"] is not None:

                    self.assertEqual(
                        parameters["math_question"],
                        data["math_question"]
                    )

                else:

                    self.assertNotIn(
                        "math_question",
                        parameters
                    )

                # Arithmetic questions do not have answer choices
                self.assertNotIn(
                    "math_choices",
                    parameters
                )

                # Numeric answers do not need extra formatting
                self.assertNotIn(
                    "math_answer",
                    parameters
                )


    def test_all_fill_in_blank_math_formatting(self):

        expected = {
            "CA-FB-01": {
                "answer": "6",
                "math_question": (
                    r"If \(f(x)=x+6\), then its inverse is "
                    r"\(f^{-1}(x)=x-\underline{\qquad}\). "
                    r"Enter the missing number."
                ),
            },
            "CA-FB-02": {
                "answer": "4",
                "math_question": (
                    r"The degree of the polynomial "
                    r"\(5x^{4}-3x^{2}+1\) is "
                    r"\(\underline{\qquad}\). "
                    r"Enter the missing number."
                ),
            },
            "CA-FB-03": {
                "answer": "3",
                "math_question": (
                    r"When \(x^{2}+5x+6\) is divided by \(x+2\), "
                    r"the quotient is \(x+\underline{\qquad}\). "
                    r"Enter the missing number."
                ),
            },
            "CA-FB-04": {
                "answer": "+",
                "math_question": (
                    r"Complete the logarithm product rule: "
                    r"\(\log_b(uv)=\log_b(u)\;\underline{\qquad}\;\log_b(v)\). "
                    r"Enter the missing mathematical symbol."
                ),
            },
            "CA-FB-05": {
                "answer": "6",
                "math_question": (
                    r"Solve the system \(x+y=9\) and \(x-y=3\). "
                    r"The value of \(x\) is \(\underline{\qquad}\). "
                    r"Enter the missing number."
                ),
            },
        }

        for question_id, data in expected.items():

            with self.subTest(question_id=question_id):

                template = QuestionTemplate.objects.get(
                    source_reference__question_id=question_id
                )

                variation = template.variations.get()
                parameters = variation.parameters

                # Verify the question's formatted text
                self.assertEqual(
                    parameters["math_question"],
                    data["math_question"]
                )

                # Verify that a blank still exists
                self.assertIn(
                    r"\underline{\qquad}",
                    parameters["math_question"]
                )

                # Verify the original grading answer
                self.assertEqual(
                    variation.correct_answer,
                    {"value": data["answer"]}
                )

                # Fill in the Blank questions have no choices
                self.assertNotIn(
                    "math_choices",
                    parameters
                )

                # Keep the answer separate from question formatting
                self.assertNotIn(
                    "math_answer",
                    parameters
                )
