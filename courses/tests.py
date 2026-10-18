from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone

from datetime import timedelta

from assessments.models import Assignment, Submission
from .models import Course, Enrollment 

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
                'section': '101'
            }
        )

        course = Course.objects.get(
            name = 'Test Course 2'
        )

        self.assertEqual(course.section, '101')
        self.assertEqual(course.teacher, self.teacher)
        self.assertTrue(course.is_active)
        self.assertRedirects(response, reverse('course_detail', args = [course.id]), fetch_redirect_response = False)

    """ Verifies that the student dashboard displays the correct course information """
    def test_student_dashboard_displays_course_sections(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse('course_detail', args = [self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Course Navigation')
        self.assertContains(response, 'Class List')
        self.assertContains(response, 'Assignments')
        self.assertContains(response, 'Grades')
        self.assertContains(response, 'Quizzes')

    """ Verifies that the teacher dashboard displays the correct course infromation """
    def test_teacher_dashboard_displays_course_sections(self):
        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse('course_detail', args = [self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Teacher Course Navigation')
        self.assertContains(response, 'Class List')
        self.assertContains(response, 'Assignments')
        self.assertContains(response, 'Grades')
        self.assertContains(response, 'Quizzes')
        self.assertContains(response, 'Question Bank')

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
            score = 90
        )

        Submission.objects.create(
            assignment = assignment2,
            student = self.student,
            score = 40
        )

        self.client.force_login(self.student)

        response = self.client.get(
            reverse('course_detail', args = [self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['overall_grade'], 86.67)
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
            score = 90
        )

        Submission.objects.create(
            assignment = assignment,
            student = test_student,
            score = 70
        )

        self.client.force_login(self.teacher)

        response = self.client.get(
            reverse('course_detail', args=[self.course.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['class_average'], 80.0)
        self.assertEqual(response.context['graded_student_count'], 2)
        self.assertContains(response, '80.0%')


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