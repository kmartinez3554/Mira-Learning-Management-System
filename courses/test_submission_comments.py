import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from assessments.models import Assignment, Submission
from .models import Course, Enrollment

User = get_user_model()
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