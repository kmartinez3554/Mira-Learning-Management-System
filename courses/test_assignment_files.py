import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from assessments.models import Assignment
from question_bank.models import AssignmentQuestion, QuestionTemplate, TemplateVariation
from .documents import format_answer
from .models import Course, Enrollment

User = get_user_model()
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
            problem_type=QuestionTemplate.ProblemType.SHORT_ANSWER,
            subject="Algebra",
            topic="Linear equations",
        )
        TemplateVariation.objects.create(
            question_template=self.linear,
            rendered_question="Solve 2x + 3 = 7",
            correct_answer={"value": 2},
        )
        self.slope = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.SHORT_ANSWER,
            subject="Algebra",
            topic="Slope",
        )
        TemplateVariation.objects.create(
            question_template=self.slope,
            rendered_question="Find the slope through (0,0) and (2,4)",
            correct_answer={"value": 2, "units": "rise over run"},
        )
        self.factoring = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.SHORT_ANSWER,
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