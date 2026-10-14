from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from courses .models import Course
from .models import QuestionTemplate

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
            problem_type="short_answer",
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