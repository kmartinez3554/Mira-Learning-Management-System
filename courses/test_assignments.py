import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from assessments.models import Assignment
from .models import Course, Enrollment

User = get_user_model()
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