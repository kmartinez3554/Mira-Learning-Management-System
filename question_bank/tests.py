from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from assessments.models import Assignment
from courses .models import Course
from .models import (
    QuestionTemplate,
    TemplateVariation,
    AssignmentQuestion,
)

class QuestionsBankAccessTests(TestCase):
    def setUp(self):
        User = get_user_model()

        #teacher creation for testing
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

        #student creation for testing
        self.student = User.objects.create_user(
            email="student@example.com",
            password="TestPass123",
            role="student",
        )

        #courses for teacher A and B
        self.course_a = Course.objects.create(
            name="Course A",
            teacher=self.teacher_a,
        )

        self.course_b = Course.objects.create(
            name="Course B",
            teacher=self.teacher_b,
        )

        #question template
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
        #Teacher A Login
        self.client.force_login(self.teacher_a)

        #Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        #HTTP GET request 200 OK
        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "Algebra 1")

    def test_other_teacher_cannot_access_course(self):
        #Teacher B Login
        self.client.force_login(self.teacher_b)

        #Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        #HTTP GET request 404 - NO ACCESS
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_access_course(self):
        #Student Login
        self.client.force_login(self.student)

        #Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        #HTTP GET request 404 - NO ACCESS
        self.assertEqual(response.status_code, 404)

    def test_logged_out_user_redirected(self):
        #Build question bank URL for course A
        url = reverse('question_bank:list', args=[self.course_a.id])

        response = self.client.get(url)

        #HTTP GET request 302 - REDIRECT TO LOGIN
        self.assertEqual(response.status_code, 302)

    def test_shared_tempalte_visible_to_other_courses(self):
        #Teacher B Login
        self.client.force_login(self.teacher_b)

        #Build question bank URL for course B
        url = reverse('question_bank:list', args=[self.course_b.id])

        response = self.client.get(url)

        #HTTP GET request 200 OK
        self.assertEqual(response.status_code, 200)

        #Shared template from course A should be visible in course B
        self.assertContains(response, "Algebra 1")

    def test_example_question_and_answer_displayed(self):
        #Create a variation for addition template
        TemplateVariation.objects.create(
            question_template=self.template,
            parameters={"x": 5, "y": 3},
            rendered_question="Solve: What is 3 + 5?",
            correct_answer="8"
        )

        #Login as course teacher
        self.client.force_login(self.teacher_a)

        url = reverse(
            "question_bank:list",
            args=[self.course_a.id]
        )

        response = self.client.get(url)

        #Check if example question appears
        self.assertContains(response, "What is 3 + 5?")
        
        #Check if answer section appears
        self.assertContains(response, "Correct Answer")
        self.assertContains(response, "8")

    def test_subject_filter_and_sort(self):
        # Create a Science template.
        QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Science",
            unit="Unit 2",
            topic="Gravity",
            formula={},
            answer_template={},
            difficulty="medium"
        )

        # Create an Art template.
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

        # Test 1: Filter to Science.
        response = self.client.get(
            url,
            {"subject": "Science"}
        )

        # Get the topics actually returned by the database.
        topics = list(
            response.context["templates"].values_list(
                "topic",
                flat=True
            )
        )

        # Only the Science question should be returned.
        self.assertEqual(topics, ["Gravity"])

        # Test 2: Sort subjects A-Z.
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

        # Test 3: Sort subjects Z-A.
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

    def test_template_can_be_added_to_assignment(self):
        #create assignment in Course A
        assignment = Assignment.objects.create(
            course=self.course_a,
            title="Chapter 1 Homework",
            description="Practice linear equations.",
            status=Assignment.Status.DRAFT,
        )

        #selects a template question
        AssignmentQuestion.objects.create(
            assignment=assignment,
            question_template=self.template,
        )

        #verify the assignment has a questiontemplate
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

        # Published assignments should not be editable.
        self.assertEqual(response.status_code, 404)

        # No question should have been added.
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

        # Log in as a different teacher.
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

        # Log in as a teacher.
        self.client.force_login(self.teacher_a)

        # Find the Create Assignment URL.
        url = reverse(
            "question_bank:create_assignment",
            args=[self.course_a.id],
        )

        # Simulate opening the page.
        response = self.client.get(url)

        # The page should load successfully.
        self.assertEqual(response.status_code, 200)

        # Make sure the correct HTML template is used.
        self.assertTemplateUsed(
            response,
            "question_bank/create_assignment.html",
        )

    def test_other_teacher_cannot_create_assignment(self):

        # Log in as Teacher B.
        self.client.force_login(self.teacher_b)

        # Try to create an assignment in Teacher A's course.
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

        # Teacher B should be denied access.
        self.assertEqual(response.status_code, 404)

        # Verify the assignment was never created.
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

        # Invalid form should display again.
        self.assertEqual(response.status_code, 200)

        # An assignment should not have been created.
        self.assertFalse(
            Assignment.objects.filter(
                course=self.course_a,
                title="Empty Homework",
            ).exists()
        )
    
    # KAN-359: Find a topic with a spelling mistake.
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

        # The typo should find Algebra, not Geometry.
        self.assertEqual(topics, ["Algebra 1"])

        # The search field should be displayed.
        self.assertContains(response, 'name="search"')

    # KAN-359: Find a subject with a spelling mistake.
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

        # Misspelled Mathematics should match Algebra 1.
        self.assertEqual(topics, ["Algebra 1"])

    # KAN-359: Fuzzy search works with existing filters.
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

        # Science is excluded by the subject filter.
        # Matching Mathematics topics remain sorted.
        self.assertEqual(
            topics,
            ["Algebra 1", "Algebra 3"],
        )

    # KAN-359: Unrelated searches return no templates.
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
        # Log in as a teacher who owns the Course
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

    # KAN-359: Verify simplified search interface.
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
        # Create a sample question template.
        template = QuestionTemplate.objects.create(
            problem_type=problem_type,
            subject="College Algebra",
            unit="1.1",
            topic="Test Question",
        )

        # Create a question variation with a saved answer.
        variation = TemplateVariation.objects.create(
            question_template=template,
            parameters={},
            correct_answer=answer,
            rendered_question="Example question",
        )

        return variation

    def test_arithmetic_answer(self):
        # Arithmetic answer stored using "value".
        variation = self.create_variation(
            "arithmetic",
            {"value": 11}
        )

        self.assertEqual(variation.rendered_answer, "11")

    def test_multiple_choice_answer(self):
        # Multiple-choice answer stored using "ans".
        variation = self.create_variation(
            "multiple_choice",
            {"ans": "B"}
        )

        self.assertEqual(variation.rendered_answer, "B")

    def test_true_false_answer(self):
        # Boolean answers should display correctly.
        variation = self.create_variation(
            "true_false",
            {"ans": False}
        )

        self.assertEqual(variation.rendered_answer, "False")

    def test_short_answer(self):
        # Short Answer should display the saved correct answer.
        variation = self.create_variation(
            "short_answer",
            {"value": "repeating"}
        )

        self.assertEqual(
            variation.rendered_answer,
            "repeating"
        )

    def test_fill_in_blank_answer(self):
        # Fill in the Blank should also display its answer.
        variation = self.create_variation(
            "fill_in_blank",
            {"value": "repeating"}
        )

        self.assertEqual(
            variation.rendered_answer,
            "repeating"
        )

    def test_integer_answer(self):
        # Older questions may store answers directly as numbers.
        variation = self.create_variation(
            "short_answer",
            8
        )

        self.assertEqual(variation.rendered_answer, "8")

    def test_missing_answer(self):
        # A missing answer should show a helpful message.
        variation = self.create_variation(
            "arithmetic",
            {}
        )

        self.assertEqual(
            variation.rendered_answer,
            "Answer unavailable"
        )

    def test_empty_answer(self):
        # An empty answer should also be handled.
        variation = self.create_variation(
            "arithmetic",
            {"value": ""}
        )

        self.assertEqual(
            variation.rendered_answer,
            "Answer unavailable"
        )