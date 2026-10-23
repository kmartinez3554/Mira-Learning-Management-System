import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from assessments.models import Assignment
from .models import Course, Enrollment

User = get_user_model()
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