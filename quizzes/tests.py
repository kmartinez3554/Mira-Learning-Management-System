from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from courses.models import Course, Enrollment
from question_bank.models import QuestionTemplate, TemplateVariation
from quizzes.models import Quiz, QuizQuestion

User = get_user_model()


class QuizTests(TestCase):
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
        self.course = Course.objects.create(name="Algebra 101", section="01", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)

        self.template_mc = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
            subject="Algebra",
            topic="Multiple Choice",
        )
        TemplateVariation.objects.create(
            question_template=self.template_mc,
            rendered_question="Which is A?",
            correct_answer={"ans": "A"},
        )

        self.template_tf = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.TRUE_FALSE,
            subject="Algebra",
            topic="True or False",
        )
        TemplateVariation.objects.create(
            question_template=self.template_tf,
            rendered_question="True or false: Is true true?",
            correct_answer={"ans": "True"},
        )

        self.list_url = reverse("quizzes:viewAllQuizzes", args=[self.course.id])
        self.create_url = reverse("quizzes:quiz_create", args=[self.course.id])

    def test_teacher_sees_create_quiz_button(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create Quiz")

    def test_student_does_not_see_create_quiz_button(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-bs-target="#new-quiz"')

    def test_teacher_creates_quiz_as_draft(self):
        self.client.force_login(self.teacher)
        data = {
            "title": "Quiz 1",
            "description": "First quiz",
            "weight": 50,
            "attempts_allowed": 2,
            "status": Quiz.Status.DRAFT,
        }
        response = self.client.post(self.create_url, data)
        quiz = Quiz.objects.get(title="Quiz 1")
        self.assertRedirects(response, f"{self.list_url}?created={quiz.id}")
        self.assertEqual(quiz.status, Quiz.Status.DRAFT)
        self.assertFalse(quiz.is_published)
        self.assertEqual(quiz.weight, 50)
        self.assertEqual(quiz.course, self.course)

    def test_student_cannot_see_draft_quiz(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Draft Quiz",
            status=Quiz.Status.DRAFT,
            is_published=False,
        )
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertNotContains(response, "Draft Quiz")

    def test_student_can_see_published_quiz(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Published Quiz",
            status=Quiz.Status.PUBLISHED,
            is_published=True,
        )
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, "Published Quiz")

    def test_other_teacher_cannot_create_quiz(self):
        self.client.force_login(self.other_teacher)
        response = self.client.post(self.create_url, {"title": "Quiz", "weight": 10})
        self.assertRedirects(response, reverse("course_list"))
        self.assertFalse(Quiz.objects.filter(title="Quiz").exists())

    def test_quiz_detail_has_add_existing_dropdown_with_types(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Quiz",
            status=Quiz.Status.DRAFT,
        )
        self.client.force_login(self.teacher)
        detail_url = reverse("quizzes:quiz_detail", args=[self.course.id, quiz.id])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add Existing")
        for choice_val, choice_label in QuestionTemplate.ProblemType.choices:
            self.assertContains(response, choice_label)

    def test_add_existing_lists_filtered_templates_and_adds_question(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Quiz for Questions",
            status=Quiz.Status.DRAFT,
        )
        self.client.force_login(self.teacher)
        add_url = reverse("quizzes:quiz_add_existing", args=[self.course.id, quiz.id])

       
        response = self.client.get(f"{add_url}?type=multiple_choice")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Multiple Choice")
        self.assertNotContains(response, "True or False")

       
        post_response = self.client.post(f"{add_url}?type=multiple_choice", {
            "question_template_id": self.template_mc.id,
        })
        detail_url = reverse("quizzes:quiz_detail", args=[self.course.id, quiz.id])
        self.assertRedirects(post_response, detail_url)

        self.assertEqual(quiz.questions.count(), 1)
        q = quiz.questions.first()
        self.assertEqual(q.question_template, self.template_mc)
        self.assertEqual(q.template_variation.rendered_question, "Which is A?")

