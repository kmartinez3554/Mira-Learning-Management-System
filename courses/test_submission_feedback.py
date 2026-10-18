from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from assessments.models import Assignment, Submission
from .models import Course, Enrollment

User = get_user_model()


class SubmissionFeedbackTests(TestCase):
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
        self.classmate = User.objects.create_user(
            email="classmate@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Test Course", section="101", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        Enrollment.objects.create(course=self.course, student=self.classmate)
        self.assignment = Assignment.objects.create(
            course=self.course,
            title="Two-Step Equations",
            status=Assignment.Status.PUBLISHED,
            points_possible=100,
        )
        self.submission = Submission.objects.create(assignment=self.assignment, student=self.student)
        self.list_url = reverse("assignment_list", args=[self.course.id])

    def view_as(self, user):
        self.client.force_login(user)
        return self.client.get(self.list_url)

    def test_ungraded_submission_says_not_graded(self):
        response = self.view_as(self.student)
        self.assertContains(response, "Not graded yet")
        self.assertNotContains(response, "Teacher feedback")

    def test_student_sees_grade(self):
        self.submission.score = Decimal("90.00")
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "90 / 100")
        self.assertNotContains(response, "Not graded yet")

    def test_partial_points_shown(self):
        self.submission.score = Decimal("86.50")
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "86.50 / 100")

    def test_student_sees_feedback(self):
        self.submission.score = Decimal("90.00")
        self.submission.feedback = "Great work. Watch your signs on #4."
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "Teacher feedback")
        self.assertContains(response, "Great work. Watch your signs on #4.")

    def test_feedback_shown_before_score(self):
        self.submission.feedback = "Resubmit page 2, it was blank."
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "Resubmit page 2, it was blank.")
        self.assertContains(response, "Not graded yet")

    def test_excused_shown(self):
        self.submission.grading_status = Submission.GradingStatus.EXCUSED
        self.submission.save()
        response = self.view_as(self.student)
        self.assertContains(response, "Excused")
        self.assertNotContains(response, "Not graded yet")

    def test_feedback_html_is_escaped(self):
        self.submission.feedback = "<b>bold</b>"
        self.submission.save()
        response = self.view_as(self.student)
        self.assertNotContains(response, "<b>bold</b>")
        self.assertContains(response, "&lt;b&gt;bold&lt;/b&gt;")

    def test_classmate_cannot_see_others_feedback(self):
        self.submission.score = Decimal("90.00")
        self.submission.feedback = "Private note for student one."
        self.submission.save()
        response = self.view_as(self.classmate)
        self.assertNotContains(response, "Private note for student one.")
        self.assertNotContains(response, "90 / 100")

    def test_submissions_in_admin(self):
        admin_user = User.objects.create_superuser(email="admin@example.com", password="adminpass123")
        self.client.force_login(admin_user)
        response = self.client.get(reverse("admin:assessments_submission_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Two-Step Equations")