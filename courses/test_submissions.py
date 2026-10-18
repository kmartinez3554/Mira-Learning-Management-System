import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from assessments.models import Assignment, Submission
from .models import Course, Enrollment

User = get_user_model()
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