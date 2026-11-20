from assessments.models import Assignment
from question_bank.models import AssignmentQuestion, QuestionTemplate, TemplateVariation
import shutil
import tempfile
from django.test import TestCase, override_settings
from .documents import format_answer
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.base import ContentFile
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone

from datetime import datetime, timedelta
from decimal import Decimal

from assessments.models import Assignment, Submission
from .models import Course, Enrollment, CourseGrader
from quizzes.models import Quiz
from courses.models import Course, Enrollment

User = get_user_model()

class CourseListTests(TestCase):

    def setUp(self):

        self.teacher = User.objects.create_user(
            email = 'teacher@example.com',
            password = "testpassword123",
            role = User.Role.TEACHER
        )

        self.student = User.objects.create_user(
            email = 'student@example.com',
            password = 'testpassword123',
            role = User.Role.STUDENT 
        )

        self.course = Course.objects.create(
            name = 'Test Course',
            section = '101',
            teacher = self.teacher
        )

        Enrollment.objects.create(
            course = self.course,
            student = self.student
        )

    """ Verifies that only authenticated users can access course_list """
    def test_course_list_requires_login(self):
        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 302)

    """ Verifies that teachers can properly access course_list """
    def test_teacher_can_view_courses(self):
        self.client.force_login(self.teacher)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Course')

    """ Verifies that students can properly access course_list """
    def test_student_can_view_enrolled_courses(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Course')

    """ Verifies that course name and section display in course_list """
    def test_course_list_displays_name_and_section(self):
        self.client.force_login(self.teacher)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Course')
        self.assertContains(response, "Section: 101")

    """ Verifies that a teacher sees empty message when no courses are assigned."""
    def test_teacher_with_no_courses_sees_empty_message(self):
        Course.objects.all().delete()

        self.client.force_login(self.teacher)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No courses have been created.')

    """ Verifies that a student sees empty message when no courses are assigned."""
    def test_student_with_no_courses_sees_empty_message(self):
        Enrollment.objects.all().delete()

        self.client.force_login(self.student)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Currently not enrolled in any courses.')

    """ Verifies that the correct courses are in the correct categories """
    def test_active_courses_appear_above_inactive_courses(self):
        inactive_course = Course.objects.create(
            name = 'Test Course',
            section = '101',
            teacher = self.teacher,
            is_active = False
        )

        self.client.force_login(self.teacher)

        response = self.client.get(reverse('course_list'))

        self.assertEqual(response.status_code, 200)

        self.assertQuerySetEqual(
            response.context['active_courses'],
            [self.course]
        )

        self.assertQuerySetEqual(
            response.context['inactive_courses'],
            [inactive_course]
        )

        content = response.content.decode()

        self.assertLess(content.index('Active Courses'), content.index('Inactive Courses'))

    """ Verifies that the correct courses populate when searched for """
    def test_course_search_filters_by_name_and_section(self):
        Course.objects.create(
            name = 'Test Course',
            section = '101',
            teacher = self.teacher
        )

        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse('course_list'), {'search': 'Test'}
        )

        self.assertContains(response, 'Test Course')
        self.assertNotContains(response, 'Algebra')

        response = self.client.get(
            reverse('course_list'), {'search': '101'}
        )

        self.assertContains(response, 'Test')
        self.assertNotContains(response, 'Algebra')

    """ Verifies that filtering by status works properly """
    def test_filter_courses_by_status(self):
        inactive_course = Course.objects.create(
            name = 'Test Course 2',
            section = '101',
            teacher = self.teacher,
            is_active = False
        )

        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse('course_list'),
            {'status': 'active'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Course')
        self.assertNotContains(response, 'Test Course 2')

        response = self.client.get(
            reverse('course_list'),
            {'status': 'inactive'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Course 2')
        self.assertNotContains(response, 'Algebra')

    """ Verifies the course card leads to the correct course detail page """
    def test_course_list_links_to_course_detail(self):
        self.client.force_login(self.teacher)

        response = self.client.get(reverse('course_list'))

        course_url = reverse(
            'course_detail',
            args = [self.course.id]
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'href = "{course_url}"')

    """ Verifies that a teacher can access the course creation """
    def test_teacher_can_create_course(self):
        self.client.force_login(self.teacher)

        response = self.client.post(
            reverse('course_create'),
            {
                'name': 'Test Course 2',
                'section': '101',
                'description': 'Course creation regression',
                'start_date': '2026-10-16',
                'end_date': '2026-10-31',
                'semester': 'fall',
            }
        )

        course = Course.objects.get(
            name = 'Test Course 2'
        )

        self.assertEqual(course.section, '101')
        self.assertEqual(course.course_code, '')
        self.assertEqual(course.description, 'Course creation regression')
        self.assertEqual(course.start_date.isoformat(), '2026-10-16')
        self.assertEqual(course.end_date.isoformat(), '2026-10-31')
        self.assertEqual(course.semester, 'fall')
        self.assertEqual(course.teacher, self.teacher)
        self.assertTrue(course.is_active)
        self.assertRedirects(response, reverse('course_detail', args = [course.id]), fetch_redirect_response = False)

    """ Verifies that unsubmitted assignments populate on student dashboard """
    def test_student_sees_unsubmitted_assignments(self):
        assignment = Assignment.objects.create(
            course = self.course,
            title = 'Algebra Assignment',
            description = 'Complete Assignment',
            status = Assignment.Status.PUBLISHED
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse('course_detail', args = [self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pending Assignments')
        self.assertContains(response, 'Algebra Assignment')
        self.assertContains(response, 'Not Submitted')

        self.assertIn(
            assignment,
            response.context['pending_assignments']
        )

    """Verifies that overdue assignments appear on student dashboard """
    def test_student_sees_overdue_assignments(self):
        overdue = Assignment.objects.create(
            course = self.course,
            title = 'Late Test Assignment',
            status = Assignment.Status.PUBLISHED,
            due_at = timezone.now() - timedelta(days=2)
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse('course_detail', args = [self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Late Test Assignment')
        self.assertContains(response, 'Overdue')

        self.assertIn(
            overdue,
            response.context['overdue_assignments']
        )

        self.assertNotIn(
            overdue,
            response.context['pending_assignments']
        )

    """ Verifies that teachers can see any assignments awaiting grading """
    def test_teacher_sees_submissions_awaiting_grading(self):
        assignment = Assignment.objects.create(
            course = self.course,
            title = 'Test Course 2',
            status = Assignment.Status.PUBLISHED
        )

        submission = Submission.objects.create(
            assignment = assignment,
            student = self.student
        )

        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse('course_detail', args = [self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'To Be Graded')
        self.assertContains(response, 'Test Course 2')
        self.assertContains(response, self.student.email)

        self.assertIn(
            submission,
            response.context['awaiting_grading']
        )

    """ Verifies that the grade calculation is correct """
    def test_overall_grade_calculation(self):
        assignment1 = Assignment.objects.create(
            course = self.course,
            title = "Test HW",
            points_possible = 100,
            status = Assignment.Status.PUBLISHED
        )

        assignment2 = Assignment.objects.create(
            course = self.course,
            title = "Test HW2",
            points_possible = 50,
            status = Assignment.Status.PUBLISHED
        )

        Submission.objects.create(
            assignment = assignment1,
            student = self.student,
            score = 90,
            grading_status = Submission.GradingStatus.FINALIZED,
        )

        Submission.objects.create(
            assignment = assignment2,
            student = self.student,
            score = 40,
            grading_status = Submission.GradingStatus.FINALIZED,
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse('course_detail', args = [self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['overall_grade'], Decimal('86.67'))
        self.assertEqual(response.context['earned_points'], 130)
        self.assertEqual(response.context['possible_points'], 150)

    """ Verifies that teacher can properly see class average """
    def test_teacher_sees_class_average(self):
        test_student = User.objects.create_user(
            email = 'teststudent@example.com',
            password = 'testpass123',
            role = User.Role.STUDENT
        )

        Enrollment.objects.create(
            course = self.course,
            student = test_student
        )

        assignment = Assignment.objects.create(
            course = self.course,
            title = 'Test HW',
            points_possible = 100,
            status = Assignment.Status.PUBLISHED
        )

        Submission.objects.create(
            assignment = assignment,
            student = self.student,
            score = 90,
            grading_status = Submission.GradingStatus.FINALIZED,
        )

        Submission.objects.create(
            assignment = assignment,
            student = test_student,
            score = 70,
            grading_status = Submission.GradingStatus.FINALIZED,
        )

        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse('course_detail', args=[self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['class_average'], Decimal('80.00'))
        self.assertEqual(response.context['graded_student_count'], 2)
        self.assertContains(response, '80.00%')

    def test_student_can_see_work_to_do_widget(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("course_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Work To Do")
        self.assertContains(response, "Calendar")


class CourseCreationValidationTests(TestCase):

    def setUp(self):
        self.teacher = User.objects.create_user(
            email='validation_teacher@example.com',
            password='testpassword123',
            role=User.Role.TEACHER
        )
        self.client.force_login(self.teacher)

    def test_valid_course_creation(self):
        response = self.client.post(
            reverse('course_create'),
            {
                'name': 'Validation Test Course',
                'section': '202',
                'description': 'Test course description',
                'start_date': '2026-10-16',
                'end_date': '2026-12-10',
                'semester': 'fall'
            }
        )

        course = Course.objects.get(name='Validation Test Course')
        self.assertEqual(course.teacher, self.teacher)
        self.assertTrue(course.is_active)
        self.assertEqual(course.semester, 'fall')
        self.assertRedirects(
            response,
            reverse('course_detail', args=[course.id]),
            fetch_redirect_response=False
        )

    def test_missing_course_name(self):
        response = self.client.post(
            reverse('course_create'),
            {'name': '', 'section': '202'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Course.objects.filter(section='202').exists())
        self.assertFormError(
            response.context['form'],
            'name',
            'This field is required.'
        )

    def test_missing_section(self):
        response = self.client.post(
            reverse('course_create'),
            {'name': 'Missing Section Test', 'section': ''}
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Course.objects.filter(name='Missing Section Test').exists()
        )
        self.assertFormError(
            response.context['form'],
            'section',
            'This field is required.'
        )

    def test_duplicate_course(self):
        Course.objects.create(
            name='Duplicate Test Course',
            section='202',
            teacher=self.teacher
        )

        response = self.client.post(
            reverse('course_create'),
            {'name': 'Duplicate Test Course', 'section': '202'}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            Course.objects.filter(
                name='Duplicate Test Course',
                section='202'
            ).count(),
            1
        )
        self.assertContains(
            response,
            'A course with this name and section already exists.'
        )

    def test_end_date_before_start_date(self):
        response = self.client.post(
            reverse('course_create'),
            {
                'name': 'Invalid Date Test',
                'section': '203',
                'start_date': '2026-12-10',
                'end_date': '2026-10-16',
                'semester': 'fall'
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Course.objects.filter(name='Invalid Date Test').exists()
        )
        self.assertFormError(
            response.context['form'],
            'end_date',
            'End date cannot be before the start date.'
        )


class AssignmentDocumentTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.other_teacher = User.objects.create_user(
            email="other@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Test Course", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)

        self.draft = Assignment.objects.create(course=self.course, title="Linear Practice", status=Assignment.Status.DRAFT)
        self.published = Assignment.objects.create(course=self.course, title="Live Practice", status=Assignment.Status.PUBLISHED)

        self.linear = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Algebra",
            topic="Linear equations",
        )
        TemplateVariation.objects.create(
            question_template=self.linear,
            rendered_question="Solve 2x + 3 = 7",
            correct_answer={"value": 2},
        )
        self.factoring = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Algebra",
            topic="Factoring",
        )

        self.first = AssignmentQuestion.objects.create(assignment=self.draft, question_template=self.linear)
        self.second = AssignmentQuestion.objects.create(assignment=self.draft, question_template=self.factoring)

    def doc_url(self, assignment):
        return reverse("assignment_document", args=[self.course.id, assignment.id])

    def remove_url(self, assignment, link):
        return reverse("assignment_remove_question", args=[self.course.id, assignment.id, link.id])

    def test_teacher_sees_problems_in_order(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.doc_url(self.draft))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("Solve 2x + 3 = 7", content)
        self.assertLess(content.index("Solve 2x + 3 = 7"), content.index("Factoring"))

    def test_template_without_variation_shows_topic(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.doc_url(self.draft))
        self.assertContains(response, "No example question yet")

    def test_empty_assignment_message(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.doc_url(self.published))
        self.assertContains(response, "No problems yet.")

    def test_draft_has_add_and_remove_controls(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.doc_url(self.draft))
        self.assertContains(response, reverse("question_bank:list", args=[self.course.id]))
        self.assertContains(response, self.remove_url(self.draft, self.first))

    def test_published_is_read_only(self):
        AssignmentQuestion.objects.create(assignment=self.published, question_template=self.linear)
        self.client.force_login(self.teacher)
        response = self.client.get(self.doc_url(self.published))
        self.assertContains(response, "so its problems can't be changed")
        self.assertNotContains(response, ">Remove<")

    def test_student_redirected(self):
        self.client.force_login(self.student)
        response = self.client.get(self.doc_url(self.draft))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_other_teacher_redirected(self):
        self.client.force_login(self.other_teacher)
        response = self.client.get(self.doc_url(self.draft))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_teacher_removes_problem(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.remove_url(self.draft, self.first))
        self.assertRedirects(response, f"{self.doc_url(self.draft)}?removed=1")
        self.assertFalse(AssignmentQuestion.objects.filter(pk=self.first.pk).exists())
        self.assertTrue(AssignmentQuestion.objects.filter(pk=self.second.pk).exists())

    def test_cannot_remove_from_published(self):
        link = AssignmentQuestion.objects.create(assignment=self.published, question_template=self.linear)
        self.client.force_login(self.teacher)
        response = self.client.post(self.remove_url(self.published, link))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(AssignmentQuestion.objects.filter(pk=link.pk).exists())

    def test_student_cannot_remove(self):
        self.client.force_login(self.student)
        response = self.client.post(self.remove_url(self.draft, self.first))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assertTrue(AssignmentQuestion.objects.filter(pk=self.first.pk).exists())

    def test_assignment_list_shows_problem_count(self):
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("assignment_list", args=[self.course.id]))
        self.assertContains(response, "Problems (2)")
        self.assertContains(response, "Problems (0)")
        self.assertContains(response, self.doc_url(self.draft))

    def test_student_list_has_no_problems_link(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("assignment_list", args=[self.course.id]))
        self.assertNotContains(response, "Problems (")


FILES_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=FILES_MEDIA_ROOT)
class AssignmentFilesTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(FILES_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Algebra I", section="A", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        self.assignment = Assignment.objects.create(
            course=self.course,
            title="Linear Practice",
            status=Assignment.Status.DRAFT,
            points_possible=20,
        )

        self.linear = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Algebra",
            topic="Linear equations",
        )
        TemplateVariation.objects.create(
            question_template=self.linear,
            rendered_question="Solve 2x + 3 = 7",
            correct_answer={"value": 2},
        )
        self.slope = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Algebra",
            topic="Slope",
        )
        TemplateVariation.objects.create(
            question_template=self.slope,
            rendered_question="Find the slope through (0,0) and (2,4)",
            correct_answer={"value": 2, "units": "rise over run"},
        )
        self.factoring = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
            subject="Algebra",
            topic="Factoring",
        )

        self.linear_link = AssignmentQuestion.objects.create(assignment=self.assignment, question_template=self.linear)
        AssignmentQuestion.objects.create(assignment=self.assignment, question_template=self.slope)
        AssignmentQuestion.objects.create(assignment=self.assignment, question_template=self.factoring)

        self.generate_url = reverse("assignment_generate_files", args=[self.course.id, self.assignment.id])
        self.doc_url = reverse("assignment_document", args=[self.course.id, self.assignment.id])
        self.key_url = reverse("assignment_answer_key", args=[self.course.id, self.assignment.id])
        self.download_url = reverse("assignment_download", args=[self.course.id, self.assignment.id])

    def read(self, field):
        with field.open("rb") as stored:
            return stored.read().decode("utf-8")

    def generate(self):
        self.client.force_login(self.teacher)
        return self.client.post(self.generate_url)

    def test_generate_creates_both_files(self):
        response = self.generate()
        self.assertRedirects(response, f"{self.doc_url}?generated=1")
        self.assignment.refresh_from_db()
        self.assertTrue(self.assignment.attachment.name.startswith("assignments/linear-practice_Assignment"))
        self.assertTrue(self.assignment.answer_key.name.startswith("answer_keys/linear-practice_ANSWER_KEY"))

    def test_assignment_file_has_numbered_questions_without_answers(self):
        self.generate()
        self.assignment.refresh_from_db()
        text = self.read(self.assignment.attachment)
        self.assertIn("Linear Practice", text)
        self.assertIn("Algebra I - Section A", text)
        self.assertIn("Name:", text)
        self.assertIn("1. Solve 2x + 3 = 7", text)
        self.assertIn("2. Find the slope through (0,0) and (2,4)", text)
        self.assertIn("3. Factoring", text)
        self.assertNotIn("ANSWER KEY", text)

    def test_answer_key_has_answers(self):
        self.generate()
        self.assignment.refresh_from_db()
        text = self.read(self.assignment.answer_key)
        self.assertIn("Linear Practice - ANSWER KEY", text)
        self.assertIn("1. 2", text)
        self.assertRegex(text, r"2\. .*value: 2")
        self.assertIn("units: rise over run", text)
        self.assertIn("3. No answer available", text)

    def test_format_answer(self):
        self.assertEqual(format_answer({"value": 5}), "5")
        self.assertEqual(format_answer([1, 2]), "1, 2")
        self.assertEqual(format_answer({}), "")
        self.assertEqual(format_answer("x = 3"), "x = 3")

    def test_regenerate_replaces_files(self):
        self.generate()
        self.linear_link.delete()
        self.generate()
        self.assignment.refresh_from_db()
        text = self.read(self.assignment.attachment)
        self.assertNotIn("Solve 2x + 3 = 7", text)
        self.assertIn("1. Find the slope", text)

    def test_teacher_downloads_answer_key(self):
        self.generate()
        response = self.client.get(self.key_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("ANSWER_KEY", response["Content-Disposition"])
        self.assertIn(b"ANSWER KEY", b"".join(response.streaming_content))

    def test_student_downloads_assignment_after_publish(self):
        self.generate()
        self.assignment.refresh_from_db()
        self.assignment.status = Assignment.Status.PUBLISHED
        self.assignment.save()
        self.client.force_login(self.student)
        response = self.client.get(self.download_url)
        content = b"".join(response.streaming_content).decode("utf-8")
        self.assertIn("Solve 2x + 3 = 7", content)
        self.assertNotIn("ANSWER KEY", content)

    def test_student_cannot_download_answer_key(self):
        self.generate()
        self.client.force_login(self.student)
        response = self.client.get(self.key_url)
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_student_cannot_generate(self):
        self.client.force_login(self.student)
        response = self.client.post(self.generate_url)
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assignment.refresh_from_db()
        self.assertFalse(self.assignment.answer_key)

    def test_no_problems_blocks_generation(self):
        AssignmentQuestion.objects.filter(assignment=self.assignment).delete()
        response = self.generate()
        self.assertRedirects(response, f"{self.doc_url}?noproblems=1")
        self.assignment.refresh_from_db()
        self.assertFalse(self.assignment.attachment)
        self.assertFalse(self.assignment.answer_key)

    def test_cannot_generate_for_published(self):
        self.assignment.status = Assignment.Status.PUBLISHED
        self.assignment.save()
        response = self.generate()
        self.assertEqual(response.status_code, 404)

    def test_answer_key_404_when_missing(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.key_url)
        self.assertEqual(response.status_code, 404)

    def test_get_generate_not_allowed(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.generate_url)
        self.assertEqual(response.status_code, 405)

    def test_document_page_shows_buttons(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.doc_url)
        self.assertContains(response, "Create assignment files")
        self.generate()
        response = self.client.get(f"{self.doc_url}?generated=1")
        self.assertContains(response, "Assignment and answer key files created.")
        self.assertContains(response, self.key_url)
        self.assertContains(response, "Re-create assignment files")


ASSIGNMENT_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=ASSIGNMENT_MEDIA_ROOT)
class StudentAssignmentTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(ASSIGNMENT_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.outsider = User.objects.create_user(
            email="outsider@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Test Course", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)

        self.published = Assignment.objects.create(
            course=self.course,
            title="Two-Step Equations",
            status=Assignment.Status.PUBLISHED,
        )
        self.draft = Assignment.objects.create(
            course=self.course,
            title="Variables and Expressions",
            status=Assignment.Status.DRAFT,
        )
        self.list_url = reverse("assignment_list", args=[self.course.id])

    def attach(self, assignment, content=b"worksheet"):
        assignment.attachment.save("worksheet.pdf", SimpleUploadedFile("worksheet.pdf", content), save=True)

    def download_url(self, assignment):
        return reverse("assignment_download", args=[self.course.id, assignment.id])

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_student_sees_published_not_draft(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Two-Step Equations")
        self.assertNotContains(response, "Variables and Expressions")

    def test_student_sees_closed_assignments(self):
        self.published.status = Assignment.Status.CLOSED
        self.published.save()
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, "Two-Step Equations")
        self.assertContains(response, "Closed")

    def test_teacher_sees_drafts(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url)
        self.assertContains(response, "Variables and Expressions")
        self.assertContains(response, "Draft")

    def test_unenrolled_student_redirected(self):
        self.client.force_login(self.outsider)
        response = self.client.get(self.list_url)
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_no_file_message_when_nothing_attached(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, "No file attached")

    def test_download_link_shown_when_file_attached(self):
        self.attach(self.published)
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, self.download_url(self.published))

    def test_student_can_download_file(self):
        self.attach(self.published, b"two-step worksheet")
        self.client.force_login(self.student)
        response = self.client.get(self.download_url(self.published))
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertEqual(b"".join(response.streaming_content), b"two-step worksheet")

    def test_student_cannot_download_draft(self):
        self.attach(self.draft)
        self.client.force_login(self.student)
        response = self.client.get(self.download_url(self.draft))
        self.assertEqual(response.status_code, 404)

    def test_unenrolled_student_cannot_download(self):
        self.attach(self.published)
        self.client.force_login(self.outsider)
        response = self.client.get(self.download_url(self.published))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_download_without_file_returns_404(self):
        self.client.force_login(self.student)
        response = self.client.get(self.download_url(self.published))
        self.assertEqual(response.status_code, 404)

    def test_assignments_tab_links_to_page(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("course_detail", args=[self.course.id]))
        self.assertContains(response, f'href="{self.list_url}"')


COMMENT_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=COMMENT_MEDIA_ROOT)
class SubmissionCommentTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(COMMENT_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Test Course", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        self.assignment = Assignment.objects.create(
            course=self.course,
            title="Two-Step Equations",
            status=Assignment.Status.PUBLISHED,
        )
        self.list_url = reverse("assignment_list", args=[self.course.id])
        self.submit_url = reverse("assignment_submit", args=[self.course.id, self.assignment.id])
        self.client.force_login(self.student)

    def upload(self):
        return SimpleUploadedFile("homework.pdf", b"my work", content_type="application/pdf")

    def test_form_has_comment_box(self):
        response = self.client.get(self.list_url)
        self.assertContains(response, 'name="comment"')
        self.assertContains(response, "Comment for your teacher (optional)")

    def test_comment_saved_with_submission(self):
        self.client.post(self.submit_url, {"file": self.upload(), "comment": "  Question 3 was tricky.  "})
        submission = Submission.objects.get(assignment=self.assignment, student=self.student)
        self.assertEqual(submission.comment, "Question 3 was tricky.")

    def test_comment_is_optional(self):
        response = self.client.post(self.submit_url, {"file": self.upload()})
        self.assertRedirects(response, f"{self.list_url}?submitted={self.assignment.id}")
        self.assertEqual(Submission.objects.get().comment, "")

    def test_comment_shown_after_submitting(self):
        self.client.post(self.submit_url, {"file": self.upload(), "comment": "Question 3 was tricky."})
        response = self.client.get(self.list_url)
        self.assertContains(response, "Your comment")
        self.assertContains(response, "Question 3 was tricky.")

    def test_no_comment_section_when_blank(self):
        self.client.post(self.submit_url, {"file": self.upload()})
        response = self.client.get(self.list_url)
        self.assertNotContains(response, "Your comment")

    def test_comment_too_long_rejected(self):
        response = self.client.post(self.submit_url, {"file": self.upload(), "comment": "x" * 1001})
        self.assertRedirects(response, f"{self.list_url}?toolong={self.assignment.id}")
        self.assertFalse(Submission.objects.exists())
        response = self.client.get(f"{self.list_url}?toolong={self.assignment.id}")
        self.assertContains(response, "Comments can be at most 1000 characters.")

    def test_comment_at_limit_accepted(self):
        self.client.post(self.submit_url, {"file": self.upload(), "comment": "x" * 1000})
        self.assertEqual(len(Submission.objects.get().comment), 1000)

    def test_comment_without_file_rejected(self):
        response = self.client.post(self.submit_url, {"comment": "Forgot my file"})
        self.assertRedirects(response, f"{self.list_url}?missing={self.assignment.id}")
        self.assertFalse(Submission.objects.exists())

    def test_comment_html_is_escaped(self):
        self.client.post(self.submit_url, {"file": self.upload(), "comment": "<script>alert(1)</script>"})
        response = self.client.get(self.list_url)
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")


class SubmissionFeedbackTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.classmate = User.objects.create_user(
            email="classmate@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Test Course", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        Enrollment.objects.create(course=self.course, student=self.classmate)
        self.assignment = Assignment.objects.create(
            course=self.course,
            title="Two-Step Equations",
            status=Assignment.Status.PUBLISHED,
            points_possible=100,
        )
        self.submission = Submission.objects.create(assignment=self.assignment, student=self.student)
        self.list_url = reverse("assignment_list", args=[self.course.id])

    def view_as(self, user):
        self.client.force_login(user)
        return self.client.get(self.list_url)

    def test_ungraded_submission_says_not_graded(self):
        response = self.view_as(self.student)
        self.assertContains(response, "Not graded yet")
        self.assertNotContains(response, "Teacher feedback")

    def test_student_sees_grade(self):
        self.submission.score = Decimal("90.00")
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "90 / 100")
        self.assertNotContains(response, "Not graded yet")

    def test_partial_points_shown(self):
        self.submission.score = Decimal("86.50")
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "86.50 / 100")

    def test_student_sees_feedback(self):
        self.submission.score = Decimal("90.00")
        self.submission.feedback = "Great work. Watch your signs on #4."
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "Teacher feedback")
        self.assertContains(response, "Great work. Watch your signs on #4.")

    def test_feedback_shown_before_score(self):
        self.submission.feedback = "Resubmit page 2, it was blank."
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "Resubmit page 2, it was blank.")
        self.assertContains(response, "Not graded yet")

    def test_excused_shown(self):
        self.submission.grading_status = Submission.GradingStatus.EXCUSED
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "Excused")
        self.assertNotContains(response, "Not graded yet")

    def test_feedback_html_is_escaped(self):
        self.submission.feedback = "<b>bold</b>"
        self.submission.save()
        response = self.view_as(self.student)
        self.assertNotContains(response, "<b>bold</b>")
        self.assertContains(response, "&lt;b&gt;bold&lt;/b&gt;")

    def test_classmate_cannot_see_others_feedback(self):
        self.submission.score = Decimal("90.00")
        self.submission.feedback = "Private note for student one."
        self.submission.save()
        response = self.view_as(self.classmate)
        self.assertNotContains(response, "Private note for student one.")
        self.assertNotContains(response, "90 / 100")

    def test_submissions_in_admin(self):
        admin_user = User.objects.create_superuser(email="admin@example.com", password="adminpass123")
        self.client.force_login(admin_user)
        response = self.client.get(reverse("admin:assessments_submission_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Two-Step Equations")


SUBMISSION_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=SUBMISSION_MEDIA_ROOT)
class StudentSubmissionTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SUBMISSION_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.outsider = User.objects.create_user(
            email="outsider@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Test Course", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)

        self.published = Assignment.objects.create(
            course=self.course,
            title="Two-Step Equations",
            status=Assignment.Status.PUBLISHED,
        )
        self.closed = Assignment.objects.create(
            course=self.course,
            title="Linear Equations Review",
            status=Assignment.Status.CLOSED,
        )
        self.draft = Assignment.objects.create(
            course=self.course,
            title="Variables and Expressions",
            status=Assignment.Status.DRAFT,
        )
        self.list_url = reverse("assignment_list", args=[self.course.id])

    def submit_url(self, assignment):
        return reverse("assignment_submit", args=[self.course.id, assignment.id])

    def upload(self, name="homework.pdf", content=b"my work"):
        return SimpleUploadedFile(name, content, content_type="application/pdf")

    def test_student_sees_upload_form_on_open_assignment(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, self.submit_url(self.published))
        self.assertContains(response, "Upload your work")

    def test_closed_assignment_has_no_upload_form(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertNotContains(response, self.submit_url(self.closed))
        self.assertContains(response, "Submissions are closed.")

    def test_teacher_does_not_see_upload_form(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url)
        self.assertNotContains(response, "Upload your work")

    def test_student_can_submit_file(self):
        self.client.force_login(self.student)
        response = self.client.post(self.submit_url(self.published), {"file": self.upload(content=b"two-step answers")})
        self.assertRedirects(response, f"{self.list_url}?submitted={self.published.id}")
        submission = Submission.objects.get(assignment=self.published, student=self.student)
        self.assertTrue(submission.file.name.startswith("submissions/"))
        with submission.file.open("rb") as stored:
            self.assertEqual(stored.read(), b"two-step answers")

    def test_submitted_assignment_shows_status_and_hides_form(self):
        self.client.force_login(self.student)
        self.client.post(self.submit_url(self.published), {"file": self.upload()})
        response = self.client.get(f"{self.list_url}?submitted={self.published.id}")
        self.assertContains(response, "Your work was submitted.")
        self.assertContains(response, "Submitted")
        self.assertNotContains(response, self.submit_url(self.published))

    def test_missing_file_is_rejected(self):
        self.client.force_login(self.student)
        response = self.client.post(self.submit_url(self.published), {})
        self.assertRedirects(response, f"{self.list_url}?missing={self.published.id}")
        self.assertFalse(Submission.objects.filter(student=self.student).exists())
        response = self.client.get(f"{self.list_url}?missing={self.published.id}")
        self.assertContains(response, "Choose a file before submitting.")

    def test_cannot_submit_twice(self):
        self.client.force_login(self.student)
        self.client.post(self.submit_url(self.published), {"file": self.upload("first.pdf", b"first")})
        self.client.post(self.submit_url(self.published), {"file": self.upload("second.pdf", b"second")})
        submissions = Submission.objects.filter(assignment=self.published, student=self.student)
        self.assertEqual(submissions.count(), 1)
        self.assertIn("first", submissions.get().file.name)

    def test_cannot_submit_to_closed_assignment(self):
        self.client.force_login(self.student)
        response = self.client.post(self.submit_url(self.closed), {"file": self.upload()})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Submission.objects.exists())

    def test_cannot_submit_to_draft_assignment(self):
        self.client.force_login(self.student)
        response = self.client.post(self.submit_url(self.draft), {"file": self.upload()})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Submission.objects.exists())

    def test_unenrolled_student_cannot_submit(self):
        self.client.force_login(self.outsider)
        response = self.client.post(self.submit_url(self.published), {"file": self.upload()})
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assertFalse(Submission.objects.exists())

    def test_teacher_cannot_submit(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.submit_url(self.published), {"file": self.upload()})
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assertFalse(Submission.objects.exists())

    def test_get_request_not_allowed(self):
        self.client.force_login(self.student)
        response = self.client.get(self.submit_url(self.published))
        self.assertEqual(response.status_code, 405)

    def test_anonymous_redirected_to_login(self):
        response = self.client.post(self.submit_url(self.published), {"file": self.upload()})
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_submission_shows_up_for_teacher_grading(self):
        self.client.force_login(self.student)
        self.client.post(self.submit_url(self.published), {"file": self.upload()})
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("course_detail", args=[self.course.id]))
        self.assertContains(response, self.student.email)


TEACHER_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEACHER_MEDIA_ROOT)
class TeacherCreateAssignmentTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEACHER_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.other_teacher = User.objects.create_user(
            email="other@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Test Course", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        self.list_url = reverse("assignment_list", args=[self.course.id])
        self.create_url = reverse("assignment_create", args=[self.course.id])

    def data(self, **overrides):
        data = {
            "title": "Factoring Practice",
            "description": "Problems 1-20",
            "due_at": "2026-12-01T23:59",
            "points_possible": "50",
            "status": "published",
        }
        data.update(overrides)
        return data

    def publish_url(self, assignment):
        return reverse("assignment_publish", args=[self.course.id, assignment.id])

    def test_teacher_sees_new_assignment_box(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url)
        self.assertContains(response, "New assignment")
        self.assertContains(response, self.create_url)
        self.assertContains(response, reverse("question_bank:create_assignment", args=[self.course.id]))

    def test_student_does_not_see_new_assignment_box(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertNotContains(response, "New assignment")
        self.assertNotContains(response, self.create_url)

    def test_teacher_creates_published_assignment(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.create_url, self.data())
        assignment = Assignment.objects.get(title="Factoring Practice")
        self.assertRedirects(response, f"{self.list_url}?created={assignment.id}")
        self.assertEqual(assignment.course, self.course)
        self.assertEqual(assignment.status, Assignment.Status.PUBLISHED)
        self.assertEqual(assignment.points_possible, 50)
        self.assertEqual(assignment.description, "Problems 1-20")
        self.assertIsNotNone(assignment.due_at)

    def test_created_message_shown(self):
        self.client.force_login(self.teacher)
        self.client.post(self.create_url, self.data())
        assignment = Assignment.objects.get()
        response = self.client.get(f"{self.list_url}?created={assignment.id}")
        self.assertContains(response, "Assignment created.")

    def test_published_assignment_visible_to_student(self):
        self.client.force_login(self.teacher)
        self.client.post(self.create_url, self.data())
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, "Factoring Practice")

    def test_draft_assignment_hidden_from_student(self):
        self.client.force_login(self.teacher)
        self.client.post(self.create_url, self.data(status="draft"))
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertNotContains(response, "Factoring Practice")

    def test_due_date_is_optional(self):
        self.client.force_login(self.teacher)
        self.client.post(self.create_url, self.data(due_at=""))
        self.assertIsNone(Assignment.objects.get().due_at)

    def test_create_with_file(self):
        self.client.force_login(self.teacher)
        upload = SimpleUploadedFile("worksheet.pdf", b"problems", content_type="application/pdf")
        self.client.post(self.create_url, {**self.data(), "attachment": upload})
        assignment = Assignment.objects.get()
        self.assertTrue(assignment.attachment.name.startswith("assignments/"))

    def test_missing_title_shows_error(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.create_url, self.data(title=""))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        self.assertContains(response, "collapse show")
        self.assertFalse(Assignment.objects.exists())

    def test_zero_points_rejected(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.create_url, self.data(points_possible="0"))
        self.assertContains(response, "Points must be at least 1.")
        self.assertFalse(Assignment.objects.exists())

    def test_closed_status_not_allowed(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.create_url, self.data(status="closed"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Assignment.objects.exists())

    def test_student_cannot_create(self):
        self.client.force_login(self.student)
        response = self.client.post(self.create_url, self.data())
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assertFalse(Assignment.objects.exists())

    def test_other_teacher_cannot_create(self):
        self.client.force_login(self.other_teacher)
        response = self.client.post(self.create_url, self.data())
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assertFalse(Assignment.objects.exists())

    def test_get_not_allowed(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 405)

    def test_teacher_sees_publish_button_on_draft(self):
        draft = Assignment.objects.create(course=self.course, title="Draft HW", status=Assignment.Status.DRAFT)
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url)
        self.assertContains(response, self.publish_url(draft))

    def test_teacher_publishes_draft(self):
        draft = Assignment.objects.create(course=self.course, title="Draft HW", status=Assignment.Status.DRAFT)
        self.client.force_login(self.teacher)
        response = self.client.post(self.publish_url(draft))
        self.assertRedirects(response, f"{self.list_url}?published={draft.id}")
        draft.refresh_from_db()
        self.assertEqual(draft.status, Assignment.Status.PUBLISHED)
        self.client.force_login(self.student)
        self.assertContains(self.client.get(self.list_url), "Draft HW")

    def test_student_cannot_publish(self):
        draft = Assignment.objects.create(course=self.course, title="Draft HW", status=Assignment.Status.DRAFT)
        self.client.force_login(self.student)
        response = self.client.post(self.publish_url(draft))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        draft.refresh_from_db()
        self.assertEqual(draft.status, Assignment.Status.DRAFT)

    def test_cannot_publish_already_published(self):
        published = Assignment.objects.create(course=self.course, title="Live HW", status=Assignment.Status.PUBLISHED)
        self.client.force_login(self.teacher)
        response = self.client.post(self.publish_url(published))
        self.assertEqual(response.status_code, 404)


class RosterUpdateTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(email='teacher@example.com', role='teacher')
        self.student = User.objects.create_user(
            email='student@example.com', first_name='Alex', last_name='Smith', role='student',
        )
        self.course = Course.objects.create(name='Algebra', teacher=self.teacher)
        self.update_url = reverse('roster_update', args=[self.course.pk])
        self.classlist_url = reverse('classlist', args=[self.course.pk])
        self.client.force_login(self.teacher)

    def test_add_student_stays_in_classlist(self):
        response = self.client.post(self.update_url, {
            'action': 'add', 'email': self.student.email,
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Enrollment.objects.filter(course=self.course, student=self.student).exists())
        self.assertContains(self.client.get(self.classlist_url), 'Alex Smith')

    def test_adding_same_student_twice_does_not_duplicate(self):
        for _ in range(2):
            response = self.client.post(self.update_url, {
                'action': 'add', 'email': self.student.email,
            })
            self.assertEqual(response.status_code, 200)
        self.assertEqual(self.course.enrollments.count(), 1)
        self.assertEqual(response.json()['message'], 'Student already in the roster.')

    def test_remove_student_preserves_their_work(self):
        Enrollment.objects.create(course=self.course, student=self.student)
        assignment = Assignment.objects.create(course=self.course, title='Homework')
        submission = Submission.objects.create(assignment=assignment, student=self.student, score=8)

        response = self.client.post(self.update_url, {
            'action': 'remove', 'student_id': self.student.pk,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Enrollment.objects.filter(course=self.course, student=self.student).exists())
        self.assertNotContains(self.client.get(self.classlist_url), 'Alex Smith')
        submission.refresh_from_db()
        self.assertEqual(submission.score, 8)
        self.assertTrue(User.objects.filter(pk=self.student.pk).exists())

    def test_unknown_email_does_not_add_student(self):
        response = self.client.post(self.update_url, {
            'action': 'add', 'email': 'missing@example.com',
        })
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], "Student couldn't be found.")
        self.assertFalse(self.course.enrollments.exists())

class GraderCourseAccessTests(TestCase):

    def setUp(self):
        self.teacher = User.objects.create_user(
            email = 'teacher@school.com',
            password = "TestPassword123!",
            role = User.Role.TEACHER
        )

        self.grader = User.objects.create_user(
            email='grader@school.com',
            password='TestPassword123!',
            role=User.Role.GRADER
        )

        self.assigned_course = Course.objects.create(
            name='Algebra I',
            section='A',
            teacher=self.teacher
        )

        self.other_course = Course.objects.create(
            name='Geometry',
            section='B',
            teacher=self.teacher
        )

        CourseGrader.objects.create(
            course=self.assigned_course,
            grader=self.grader
        )

    def test_grader_sees_only_assigned_courses(self):
        self.client.force_login(self.grader)

        response = self.client.get(
            reverse('course_list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Algebra I')
        self.assertNotContains(response, 'Geometry')

    def test_grader_can_access_assigned_course(self):
        self.client.force_login(self.grader)

        response = self.client.get(
            reverse(
                'course_detail',
                args=[self.assigned_course.id]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            'courses/course_detail_grader.html'
        )

    def test_grader_cannot_access_unassigned_course(self):
        self.client.force_login(self.grader)

        response = self.client.get(
            reverse(
                'course_detail',
                args=[self.other_course.id]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_grader_cannot_create_assignment(self):
        self.client.force_login(self.grader)

        original_count = Assignment.objects.count()

        response = self.client.post(
            reverse(
                'assignment_create',
                args = [self.assigned_course.id]
            ),
            {
                'title': 'Invalid Assignment',
                'description': 'Created by grader role',
                'points_possible': 100,
            }
        )

        self.assertRedirects(
            response,
            reverse('course_list')
        )

        self.assertEqual(
            Assignment.objects.count(),
            original_count
        )

        self.assertFalse(
            Assignment.objects.filter(
                title='Invalid Assignment'
            ).exists()
        )

    def test_grader_cannot_create_quiz(self):
        self.client.force_login(self.grader)

        original_count = Quiz.objects.count()

        response = self.client.post(
            reverse(
                'quizzes:quiz_create',
                args=[self.assigned_course.id]
            ),
            {
                'title': 'Invalid Quiz',
                'description': 'Created by grader role',
                'weight': 100,
                'attempts_allowed': 1,
            }
        )

        self.assertRedirects(
            response,
            reverse('course_list')
        )

        self.assertEqual(
            Quiz.objects.count(),
            original_count
        )

        self.assertFalse(
            Quiz.objects.filter(
                title='Invalid Quiz'
            ).exists()
        )

    def test_grader_can_view_student_information(self):
        student = User.objects.create_user(
            email = 'student@student.com',
            password = 'TestPassword123!',
            role = User.Role.STUDENT,
            first_name = 'John',
            last_name = 'Smith'
        )

        Enrollment.objects.create(
            course = self.assigned_course,
            student = student
        )

        self.client.force_login(self.grader)

        response = self.client.get(
            reverse('classlist', args = [self.assigned_course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'John Smith')
        self.assertContains(response, 'student@student.com')

    def test_grader_cannot_view_other_course_students(self):
        self.client.force_login(self.grader)

        response = self.client.get(
            reverse('classlist', args = [self.other_course.id])
        )

        self.assertRedirects(
            response,
            reverse('course_list')
        )

    def create_test_submission(self, course=None):
        if course is None:
            course = self.assigned_course

        student = User.objects.create_user(
            email=f"student{course.pk}@school.com",
            password="TestPassword123!",
            role=User.Role.STUDENT
        )

        assignment = Assignment.objects.create(
            course=course,
            title="Test Assignment",
            points_possible=100,
            status=Assignment.Status.PUBLISHED
        )

        submission = Submission.objects.create(
            assignment=assignment,
            student=student,
            comment="Test submission",
            grading_status=Submission.GradingStatus.PENDING
        )

        return submission

    def test_grader_can_submit_proposed_score(self):
        submission = self.create_test_submission()

        self.client.force_login(self.grader)

        response = self.client.post(
            reverse(
                "grader_grade_submission",
                args=[self.assigned_course.id, submission.id]
            ),
            {"proposed_score": "85.00"}
        )

        self.assertRedirects(
            response,
            reverse(
                "grader_submissions",
                args=[self.assigned_course.id]
            )
        )

        submission.refresh_from_db()

        self.assertEqual(
            submission.proposed_score,
            Decimal("85.00")
        )
        self.assertEqual(
            submission.grading_status,
            Submission.GradingStatus.REVIEW
        )
        self.assertIsNone(submission.score)

    def test_grader_cannot_exceed_maximum_score(self):
        submission = self.create_test_submission()

        self.client.force_login(self.grader)

        response = self.client.post(
            reverse(
                "grader_grade_submission",
                args=[self.assigned_course.id, submission.id]
            ),
            {"proposed_score": "150.00"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Score cannot exceed"
        )

        submission.refresh_from_db()

        self.assertIsNone(submission.proposed_score)
        self.assertEqual(
            submission.grading_status,
            Submission.GradingStatus.PENDING
        )

    def test_grader_cannot_grade_unassigned_course(self):
        submission = self.create_test_submission(
            course=self.other_course
        )

        self.client.force_login(self.grader)

        response = self.client.post(
            reverse(
                "grader_grade_submission",
                args=[self.other_course.id, submission.id]
            ),
            {"proposed_score": "85.00"}
        )

        self.assertEqual(response.status_code, 404)

        submission.refresh_from_db()
        self.assertIsNone(submission.proposed_score)

    def test_grader_can_submit_grade_with_comments(self):
        submission = self.create_test_submission()

        self.client.force_login(self.grader)

        response = self.client.post(
            reverse(
                "grader_grade_submission",
                args=[self.assigned_course.id, submission.id]
            ),
            {
                "proposed_score": "90.00",
                "feedback": "Great work!",
            }
        )

        self.assertRedirects(
            response,
            reverse(
                "grader_submissions",
                args=[self.assigned_course.id]
            )
        )

        submission.refresh_from_db()

        self.assertEqual(
            submission.proposed_score,
            Decimal("90.00")
        )

        self.assertEqual(
            submission.feedback,
            "Great work!"
        )

        self.assertEqual(
            submission.grading_status,
            Submission.GradingStatus.REVIEW
        )

        self.assertIsNone(submission.score)
    
    def test_grader_can_view_assignments(self):
        assignment = Assignment.objects.create(
            course=self.assigned_course,
            title="Read Only",
            points_possible=100,
            status=Assignment.Status.PUBLISHED,
        )

        self.client.force_login(self.grader)

        response = self.client.get(
            reverse("assignment_list", args=[self.assigned_course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, assignment.title)
        self.assertContains(response, "View Assignment")
        self.assertNotContains(response, "Create assignment")
        self.assertNotContains(response, "Upload work")


    def test_grader_can_open_read_only_assignment(self):
        assignment = Assignment.objects.create(
            course=self.assigned_course,
            title="Read Only",
            description="Complete.",
            status=Assignment.Status.PUBLISHED,
        )

        self.client.force_login(self.grader)

        response = self.client.get(
            reverse(
                "grader_assignment_detail",
                args=[self.assigned_course.id, assignment.id],
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Complete.")
        self.assertContains(response, "Read Only")
        self.assertContains(response, "Published")
        self.assertNotContains(response, "Remove")


    def test_grader_cannot_view_unassigned_course_assignment(self):
        assignment = Assignment.objects.create(
            course=self.other_course,
            title="Private Assignment",
            status=Assignment.Status.PUBLISHED,
        )

        self.client.force_login(self.grader)

        response = self.client.get(
            reverse(
                "grader_assignment_detail",
                args=[self.other_course.id, assignment.id],
            )
        )

        self.assertEqual(response.status_code, 404)


    def test_grader_cannot_view_draft_assignment(self):
        assignment = Assignment.objects.create(
            course=self.assigned_course,
            title="Draft Assignment",
            status=Assignment.Status.DRAFT,
        )

        self.client.force_login(self.grader)

        response = self.client.get(
            reverse(
                "grader_assignment_detail",
                args=[self.assigned_course.id, assignment.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    
    def test_grader_can_download_submission(self):
        submission = self.create_test_submission()

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                submission.file.save(
                    "test_submission.txt",
                    ContentFile(b"Student assignment"),
                    save=True,
                )

                self.client.force_login(self.grader)

                response = self.client.get(
                    reverse(
                        "grader_download_submission",
                        args=[self.assigned_course.id, submission.id],
                    )
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    b"".join(response.streaming_content),
                    b"Student assignment",
                )
                self.assertIn(
                    "attachment;",
                    response["Content-Disposition"],
                )


class TeacherAssignGraderTests(TestCase):

    def setUp(self):
        self.teacher = User.objects.create_user(
            email = "teacher@teacher.com",
            password = "TestPassword123!",
            role = User.Role.TEACHER,
        )

        self.other_teacher = User.objects.create_user(
            email = "otherteacher@teacher.com",
            password = "TestPassword123!",
            role = User.Role.TEACHER,
        )
        
        self.grader = User.objects.create_user(
            email = "grader@grader.com",
            password = "TestPassword123!",
            role= User.Role.GRADER,
        )

        self.student = User.objects.create_user(
            email="student@student.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.course = Course.objects.create(
            name="Algebra I",
            section="A",
            teacher=self.teacher,
        )

        self.url = reverse(
            "assign_course_grader",
            args=[self.course.id],
        )

    def test_teacher_can_see_available_graders(self):
        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse("classlist", args=[self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.grader.email)
        self.assertContains(response, "Assign Grader")

    def test_teacher_can_assign_grader(self):
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.url,
            {"grader_id": self.grader.id},
        )

        self.assertRedirects(
            response,
            reverse("classlist", args=[self.course.id]),
        )

        self.assertTrue(
            CourseGrader.objects.filter(
                course=self.course,
                grader=self.grader,
            ).exists()
        )

    def test_duplicate_assignments_are_prevented(self):
        self.client.force_login(self.teacher)

        for _ in range(2):
            self.client.post(
                self.url,
                {"grader_id": self.grader.id},
            )

        self.assertEqual(
            CourseGrader.objects.filter(
                course=self.course,
                grader=self.grader,
            ).count(),
            1,
        )
    
    def test_other_teacher_cannot_assign_grader(self):
        self.client.force_login(self.other_teacher)

        response = self.client.post(
            self.url,
            {"grader_id": self.grader.id},
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(CourseGrader.objects.exists())

    def test_student_cannot_assign_grader(self):
        self.client.force_login(self.student)

        response = self.client.post(
            self.url,
            {"grader_id": self.grader.id},
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(CourseGrader.objects.exists())

    def test_teacher_cannot_assign_student_as_grader(self):
        self.client.force_login(self.teacher)

        response = self.client.post(
            self.url,
            {"grader_id": self.student.id},
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(CourseGrader.objects.exists())

class CalendarNavigationTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            email = 'calendar@calendar.com',
            password = 'TestPassword123!',
            role = User.Role.STUDENT,
        )

    def test_student_can_view_calendar(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse('calendar')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'courses/calendar.html'
        )
        self.assertContains(response, 'My Calendar')

    def test_work_to_do_widget_links_to_calendar(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse('course_list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Work To Do')
        self.assertContains(
            response,
            'href="/calendar/"'
        )

class CalendarDueDatesTests(TestCase):

    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@teacher.com",
            password="TestPassword123!",
            role=User.Role.TEACHER,
        )

        self.student = User.objects.create_user(
            email="student@student.com",
            password="TestPassword123!",
            role=User.Role.STUDENT,
        )

        self.course = Course.objects.create(
            name="Algebra I",
            section="A",
            teacher=self.teacher,
        )

        Enrollment.objects.create(
            course=self.course,
            student=self.student,
        )

        self.client.force_login(self.student)

    def due_date(self, day):
        return timezone.make_aware(
            datetime(2026, 11, day, 17, 0)
        )

    def test_calendar_shows_assignment_due_date(self):
        Assignment.objects.create(
            course=self.course,
            title="Algebra HW",
            due_at=self.due_date(18),
            status=Assignment.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 11},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Algebra HW")
        self.assertContains(response, "November 2026")

    def test_calendar_shows_quiz_due_date(self):
        Quiz.objects.create(
            course=self.course,
            title="Algebra Quiz",
            due_at=self.due_date(20),
            status=Quiz.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 11},
        )

        self.assertContains(response, "Algebra Quiz")

    def test_same_course_events_have_same_color(self):
        Assignment.objects.create(
            course=self.course,
            title="Algebra Unique Assignment Color",
            due_at=self.due_date(18),
            status=Assignment.Status.PUBLISHED,
        )

        Quiz.objects.create(
            course=self.course,
            title="Algebra Unique Quiz Color",
            due_at=self.due_date(20),
            status=Quiz.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 11},
        )

        events = [
            event
            for week in response.context["weeks"]
            for day in week
            for event in day["events"]
        ]

        assignment_event = next(
            event for event in events
            if event["title"] == "Algebra Unique Assignment Color"
        )

        quiz_event = next(
            event for event in events
            if event["title"] == "Algebra Unique Quiz Color"
        )

        self.assertEqual(
            assignment_event["color"],
            quiz_event["color"],
        )


    def test_calendar_assignment_links_to_correct_course(self):
        assignment = Assignment.objects.create(
            course=self.course,
            title="Clickable Homework",
            due_at=self.due_date(18),
            status=Assignment.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 11},
        )

        expected_url = (
            reverse("assignment_list", args=[self.course.id])
            + f"#assignment-{assignment.id}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, expected_url)
        self.assertContains(response, "Clickable Homework")


import shutil
import tempfile
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from assessments.models import Assignment, Submission
from courses.models import Course, Enrollment

MANAGE_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MANAGE_MEDIA_ROOT)
class AssignmentManagementTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MANAGE_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        User = get_user_model()
        self.teacher = User.objects.create_user(email="mgr.teacher@example.com", password="Testpass123", role="teacher")
        self.other_teacher = User.objects.create_user(email="mgr.other@example.com", password="Testpass123", role="teacher")
        self.student = User.objects.create_user(email="mgr.student@example.com", password="Testpass123", role="student")
        self.student2 = User.objects.create_user(email="mgr.nosub@example.com", password="Testpass123", role="student")
        self.course = Course.objects.create(name="Algebra", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        Enrollment.objects.create(course=self.course, student=self.student2)
        now = timezone.now()
        self.homework = Assignment.objects.create(course=self.course, title="Homework 1", status=Assignment.Status.PUBLISHED, due_at=now + timedelta(days=3))
        self.lab = Assignment.objects.create(course=self.course, title="Lab Report", status=Assignment.Status.PUBLISHED, due_at=now - timedelta(days=3))
        self.draft = Assignment.objects.create(course=self.course, title="Draft Essay")
        self.list_url = reverse("assignment_list", args=[self.course.id])

    def url(self, name, assignment):
        return reverse(name, args=[self.course.id, assignment.id])

    def submit(self, student=None, with_file=True):
        return Submission.objects.create(
            assignment=self.homework,
            student=student or self.student,
            file=SimpleUploadedFile("work.txt", b"my work") if with_file else "",
        )

    def test_teacher_sees_manage_buttons(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url)
        self.assertContains(response, self.url("assignment_edit", self.homework))
        self.assertContains(response, self.url("assignment_delete", self.homework))
        self.assertContains(response, self.url("assignment_unpublish", self.homework))
        self.assertContains(response, self.url("assignment_submissions", self.homework))

    def test_student_does_not_see_manage_buttons(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertNotContains(response, self.url("assignment_edit", self.homework))
        self.assertNotContains(response, self.url("assignment_delete", self.homework))
        self.assertNotContains(response, self.url("assignment_submissions", self.homework))

    def test_edit_page_is_prefilled(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.url("assignment_edit", self.homework))
        self.assertContains(response, 'value="Homework 1"')

    def test_teacher_edits_assignment(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.url("assignment_edit", self.homework), {
            "title": "Homework 1 Revised",
            "description": "New instructions",
            "due_at": "",
            "points_possible": 50,
            "status": "published",
        })
        self.assertRedirects(response, f"{self.list_url}?updated={self.homework.id}")
        self.homework.refresh_from_db()
        self.assertEqual(self.homework.title, "Homework 1 Revised")
        self.assertEqual(self.homework.points_possible, 50)

    def test_invalid_edit_shows_errors(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.url("assignment_edit", self.homework), {
            "title": "",
            "points_possible": 0,
            "status": "published",
        })
        self.assertEqual(response.status_code, 200)
        self.homework.refresh_from_db()
        self.assertEqual(self.homework.title, "Homework 1")

    def test_publishing_through_edit_makes_it_visible(self):
        self.client.force_login(self.teacher)
        self.client.post(self.url("assignment_edit", self.draft), {
            "title": "Draft Essay",
            "points_possible": 100,
            "status": "published",
        })
        self.client.force_login(self.student)
        self.assertContains(self.client.get(self.list_url), "Draft Essay")

    def test_student_cannot_edit(self):
        self.client.force_login(self.student)
        response = self.client.post(self.url("assignment_edit", self.homework), {
            "title": "Hacked",
            "points_possible": 100,
            "status": "published",
        })
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.homework.refresh_from_db()
        self.assertEqual(self.homework.title, "Homework 1")

    def test_other_teacher_cannot_edit(self):
        self.client.force_login(self.other_teacher)
        response = self.client.get(self.url("assignment_edit", self.homework))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_teacher_unpublishes_assignment(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.url("assignment_unpublish", self.homework))
        self.assertRedirects(response, f"{self.list_url}?unpublished={self.homework.id}")
        self.homework.refresh_from_db()
        self.assertEqual(self.homework.status, Assignment.Status.DRAFT)
        self.client.force_login(self.student)
        self.assertNotContains(self.client.get(self.list_url), "Homework 1")

    def test_cannot_unpublish_draft(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.url("assignment_unpublish", self.draft))
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_unpublish(self):
        self.client.force_login(self.student)
        self.client.post(self.url("assignment_unpublish", self.homework))
        self.homework.refresh_from_db()
        self.assertEqual(self.homework.status, Assignment.Status.PUBLISHED)

    def test_teacher_deletes_assignment(self):
        self.client.force_login(self.teacher)
        response = self.client.post(self.url("assignment_delete", self.draft))
        self.assertRedirects(response, f"{self.list_url}?deleted=1")
        self.assertFalse(Assignment.objects.filter(pk=self.draft.pk).exists())

    def test_delete_blocked_when_submissions_exist(self):
        self.submit()
        self.client.force_login(self.teacher)
        response = self.client.post(self.url("assignment_delete", self.homework))
        self.assertRedirects(response, f"{self.list_url}?deleteblocked=1")
        self.assertTrue(Assignment.objects.filter(pk=self.homework.pk).exists())

    def test_student_cannot_delete(self):
        self.client.force_login(self.student)
        self.client.post(self.url("assignment_delete", self.draft))
        self.assertTrue(Assignment.objects.filter(pk=self.draft.pk).exists())

    def test_delete_requires_post(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.url("assignment_delete", self.draft))
        self.assertEqual(response.status_code, 405)

    def test_submissions_page_shows_who_submitted(self):
        self.submit()
        self.client.force_login(self.teacher)
        response = self.client.get(self.url("assignment_submissions", self.homework))
        self.assertContains(response, "1 of 2 students submitted this assignment.")
        self.assertContains(response, "mgr.student@example.com")
        self.assertContains(response, "mgr.nosub@example.com")
        self.assertContains(response, "Not submitted")

    def test_list_shows_submission_count(self):
        self.submit()
        self.client.force_login(self.teacher)
        self.assertContains(self.client.get(self.list_url), "Submissions (1/2)")

    def test_student_cannot_view_submissions(self):
        self.client.force_login(self.student)
        response = self.client.get(self.url("assignment_submissions", self.homework))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_teacher_downloads_submission(self):
        submission = self.submit()
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("assignment_submission_download", args=[self.course.id, self.homework.id, submission.id]))
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertEqual(b"".join(response.streaming_content), b"my work")

    def test_download_link_on_submissions_page(self):
        submission = self.submit()
        self.client.force_login(self.teacher)
        response = self.client.get(self.url("assignment_submissions", self.homework))
        self.assertContains(response, reverse("assignment_submission_download", args=[self.course.id, self.homework.id, submission.id]))

    def test_download_without_file_returns_404(self):
        submission = self.submit(with_file=False)
        self.client.force_login(self.teacher)
        response = self.client.get(reverse("assignment_submission_download", args=[self.course.id, self.homework.id, submission.id]))
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_download_submissions(self):
        submission = self.submit(student=self.student2)
        self.client.force_login(self.student)
        response = self.client.get(reverse("assignment_submission_download", args=[self.course.id, self.homework.id, submission.id]))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_other_teacher_cannot_download(self):
        submission = self.submit()
        self.client.force_login(self.other_teacher)
        response = self.client.get(reverse("assignment_submission_download", args=[self.course.id, self.homework.id, submission.id]))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_search_box_shown(self):
        self.client.force_login(self.student)
        self.assertContains(self.client.get(self.list_url), 'name="q"')

    def test_search_by_name(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url, {"q": "homework"})
        self.assertContains(response, "Homework 1")
        self.assertNotContains(response, "Lab Report")

    def test_fuzzy_search_handles_typo(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url, {"q": "homwork"})
        self.assertContains(response, "Homework 1")
        self.assertNotContains(response, "Lab Report")

    def test_filter_by_status(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url, {"status": "draft"})
        self.assertContains(response, "Draft Essay")
        self.assertNotContains(response, "Homework 1")

    def test_filter_upcoming(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url, {"due": "upcoming"})
        self.assertContains(response, "Homework 1")
        self.assertNotContains(response, "Lab Report")

    def test_filter_past_due(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url, {"due": "past"})
        self.assertContains(response, "Lab Report")
        self.assertNotContains(response, "Homework 1")

    def test_no_match_message(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url, {"q": "zzzzzz"})
        self.assertContains(response, "No assignments match your search.")
