from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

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