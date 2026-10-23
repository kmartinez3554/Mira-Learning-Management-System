from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from assessments.models import Assignment
from question_bank.models import AssignmentQuestion, QuestionTemplate, TemplateVariation
from .models import Course, Enrollment

User = get_user_model()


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
            problem_type=QuestionTemplate.ProblemType.SHORT_ANSWER,
            subject="Algebra",
            topic="Linear equations",
        )
        TemplateVariation.objects.create(
            question_template=self.linear,
            rendered_question="Solve 2x + 3 = 7",
            correct_answer={"value": 2},
        )
        self.factoring = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.SHORT_ANSWER,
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