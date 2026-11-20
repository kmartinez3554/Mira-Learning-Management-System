import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from assessments.models import Assignment, Submission
from courses.models import Course, CourseGrader, Enrollment
from quizzes.models import Quiz

from . import events
from .models import Notification
from .services import notify

User = get_user_model()
NOTIF_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=NOTIF_MEDIA_ROOT)
class NotificationTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(NOTIF_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.teacher = User.objects.create_user(email="teacher@example.com", password="Pass12345!", role=User.Role.TEACHER)
        self.student = User.objects.create_user(email="student@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.classmate = User.objects.create_user(email="classmate@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.outsider = User.objects.create_user(email="outsider@example.com", password="Pass12345!", role=User.Role.STUDENT)
        self.grader = User.objects.create_user(email="grader@example.com", password="Pass12345!", role=User.Role.GRADER)
        self.course = Course.objects.create(name="Algebra I", section="A", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        Enrollment.objects.create(course=self.course, student=self.classmate)
        CourseGrader.objects.create(course=self.course, grader=self.grader)
        self.assignment = Assignment.objects.create(
            course=self.course,
            title="Linear Practice",
            status=Assignment.Status.PUBLISHED,
            points_possible=100,
        )
        self.list_url = reverse("notification_list", args=[self.course.id])

    def titles_for(self, user):
        return list(Notification.objects.filter(recipient=user).values_list("title", flat=True))

    def submission(self):
        return Submission.objects.create(assignment=self.assignment, student=self.student)

    def test_notify_saves_and_emails(self):
        notify([self.student], self.course, "Hello", "Body", "/somewhere/")
        notification = Notification.objects.get()
        self.assertEqual(notification.recipient, self.student)
        self.assertFalse(notification.is_read)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["student@example.com"])
        self.assertIn("Hello", mail.outbox[0].subject)
        self.assertIn("http://localhost:8000/somewhere/", mail.outbox[0].body)

    def test_list_requires_login(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_outsider_redirected(self):
        self.client.force_login(self.outsider)
        response = self.client.get(self.list_url)
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_grader_can_view_page(self):
        self.client.force_login(self.grader)
        self.assertEqual(self.client.get(self.list_url).status_code, 200)

    def test_user_sees_only_own(self):
        notify([self.student], self.course, "For student")
        notify([self.classmate], self.course, "For classmate")
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, "For student")
        self.assertNotContains(response, "For classmate")

    def test_sorted_newest_first_by_default(self):
        notify([self.student], self.course, "Alpha notice")
        notify([self.student], self.course, "Beta notice")
        self.client.force_login(self.student)
        content = self.client.get(self.list_url).content.decode()
        self.assertLess(content.index("Beta notice"), content.index("Alpha notice"))

    def test_sort_oldest_first(self):
        notify([self.student], self.course, "Alpha notice")
        notify([self.student], self.course, "Beta notice")
        self.client.force_login(self.student)
        content = self.client.get(f"{self.list_url}?sort=oldest").content.decode()
        self.assertLess(content.index("Alpha notice"), content.index("Beta notice"))

    def test_viewing_marks_read(self):
        notify([self.student], self.course, "Alpha notice")
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, ">New</span>")
        self.assertFalse(Notification.objects.filter(is_read=False).exists())

    def test_delete_own(self):
        notification = notify([self.student], self.course, "Alpha notice")[0]
        self.client.force_login(self.student)
        response = self.client.post(reverse("notification_delete", args=[self.course.id, notification.id]))
        self.assertRedirects(response, f"{self.list_url}?deleted=1")
        self.assertFalse(Notification.objects.filter(pk=notification.pk).exists())

    def test_cannot_delete_others(self):
        notification = notify([self.classmate], self.course, "Alpha notice")[0]
        self.client.force_login(self.student)
        response = self.client.post(reverse("notification_delete", args=[self.course.id, notification.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Notification.objects.filter(pk=notification.pk).exists())

    def test_teacher_sends_to_class(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("notification_send", args=[self.course.id]),
            {"recipient": "all", "title": "Quiz Friday", "message": "Study chapter 2"},
        )
        self.assertRedirects(response, f"{self.list_url}?sent=2")
        self.assertEqual(Notification.objects.filter(title="Quiz Friday").count(), 2)
        self.assertEqual(len(mail.outbox), 2)

    def test_teacher_sends_to_one_student(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("notification_send", args=[self.course.id]),
            {"recipient": str(self.student.pk), "title": "See me after class"},
        )
        self.assertRedirects(response, f"{self.list_url}?sent=1")
        self.assertEqual(self.titles_for(self.student), ["See me after class"])
        self.assertEqual(self.titles_for(self.classmate), [])

    def test_send_requires_title(self):
        self.client.force_login(self.teacher)
        response = self.client.post(reverse("notification_send", args=[self.course.id]), {"recipient": "all", "title": ""})
        self.assertRedirects(response, f"{self.list_url}?senderror=1")
        self.assertFalse(Notification.objects.exists())

    def test_student_cannot_send(self):
        self.client.force_login(self.student)
        response = self.client.post(reverse("notification_send", args=[self.course.id]), {"recipient": "all", "title": "Hi"})
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assertFalse(Notification.objects.exists())

    def test_send_form_only_for_teacher(self):
        self.client.force_login(self.teacher)
        self.assertContains(self.client.get(self.list_url), "Send a notification")
        self.client.force_login(self.student)
        self.assertNotContains(self.client.get(self.list_url), "Send a notification")

    def test_publishing_assignment_notifies_students(self):
        draft = Assignment.objects.create(course=self.course, title="Draft HW", status=Assignment.Status.DRAFT)
        self.client.force_login(self.teacher)
        self.client.post(reverse("assignment_publish", args=[self.course.id, draft.id]))
        self.assertIn("New assignment: Draft HW", self.titles_for(self.student))
        self.assertIn("New assignment: Draft HW", self.titles_for(self.classmate))
        self.assertEqual(self.titles_for(self.teacher), [])

    def test_creating_published_assignment_notifies(self):
        self.client.force_login(self.teacher)
        self.client.post(
            reverse("assignment_create", args=[self.course.id]),
            {"title": "New HW", "description": "", "due_at": "", "points_possible": "10", "status": "published"},
        )
        self.assertIn("New assignment: New HW", self.titles_for(self.student))

    def test_creating_draft_does_not_notify(self):
        self.client.force_login(self.teacher)
        self.client.post(
            reverse("assignment_create", args=[self.course.id]),
            {"title": "Quiet HW", "description": "", "due_at": "", "points_possible": "10", "status": "draft"},
        )
        self.assertEqual(self.titles_for(self.student), [])

    def test_quiz_published_notifies_students(self):
        quiz = Quiz.objects.create(course=self.course, title="Quiz 1", status=Quiz.Status.PUBLISHED)
        events.quiz_published(quiz)
        self.assertIn("New quiz: Quiz 1", self.titles_for(self.student))

    def test_submission_notifies_teacher_and_grader(self):
        self.client.force_login(self.student)
        upload = SimpleUploadedFile("hw.pdf", b"my work", content_type="application/pdf")
        self.client.post(reverse("assignment_submit", args=[self.course.id, self.assignment.id]), {"file": upload})
        self.assertIn("New submission: Linear Practice", self.titles_for(self.teacher))
        self.assertIn("New submission: Linear Practice", self.titles_for(self.grader))
        self.assertEqual(self.titles_for(self.student), [])

    def test_teacher_grade_notifies_student(self):
        submission = self.submission()
        self.client.force_login(self.teacher)
        self.client.post(
            reverse("grade_submission", args=[self.course.id, submission.id]),
            {"grading_status": "finalized", "score": "90", "feedback": "Great work"},
        )
        notification = Notification.objects.get(recipient=self.student)
        self.assertEqual(notification.title, "Grade updated: Linear Practice")
        self.assertIn("90", notification.message)
        self.assertIn("Great work", notification.message)

    def test_failing_grade_alerts_teacher(self):
        submission = self.submission()
        self.client.force_login(self.teacher)
        self.client.post(
            reverse("grade_submission", args=[self.course.id, submission.id]),
            {"grading_status": "finalized", "score": "40", "feedback": ""},
        )
        self.assertTrue(
            Notification.objects.filter(recipient=self.teacher, title__contains="below 50%").exists()
        )

    def test_passing_grade_no_teacher_alert(self):
        submission = self.submission()
        self.client.force_login(self.teacher)
        self.client.post(
            reverse("grade_submission", args=[self.course.id, submission.id]),
            {"grading_status": "finalized", "score": "90", "feedback": ""},
        )
        self.assertFalse(Notification.objects.filter(recipient=self.teacher).exists())

    def test_failing_alert_not_repeated(self):
        submission = self.submission()
        self.client.force_login(self.teacher)
        url = reverse("grade_submission", args=[self.course.id, submission.id])
        self.client.post(url, {"grading_status": "finalized", "score": "40", "feedback": ""})
        self.client.post(url, {"grading_status": "finalized", "score": "30", "feedback": ""})
        self.assertEqual(
            Notification.objects.filter(recipient=self.teacher, title__contains="below 50%").count(), 1
        )

    def test_grader_proposal_notifies_teacher(self):
        submission = self.submission()
        self.client.force_login(self.grader)
        self.client.post(
            reverse("grader_grade_submission", args=[self.course.id, submission.id]),
            {"proposed_score": "80", "feedback": "Looks good"},
        )
        self.assertIn("Grade proposed: Linear Practice", self.titles_for(self.teacher))

    def test_dashboard_widget_shows_notifications(self):
        notify([self.student], self.course, "Alpha notice", "Body")
        self.client.force_login(self.student)
        response = self.client.get(reverse("course_detail", args=[self.course.id]))
        self.assertContains(response, "Alpha notice")
        self.assertContains(response, "View all notifications")
        self.assertNotContains(response, "Jane Doe")

    def test_notifications_tab_links_to_page(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("course_detail", args=[self.course.id]))
        self.assertContains(response, f'href="{self.list_url}"')
    def test_failing_quiz_alerts_teacher(self):
        from datetime import timedelta
        from decimal import Decimal
        from unittest.mock import patch
        from django.utils import timezone
        from quizzes.models import Quiz, QuizAttempt
        from quizzes.services import finalize_attempt
        quiz = Quiz.objects.create(course=self.course, title="Quiz 1", status=Quiz.Status.PUBLISHED, due_at=timezone.now() + timedelta(days=1))
        attempt = QuizAttempt.objects.create(quiz=quiz, student=self.student, attempt_number=1, points_possible=10)
        result = {"score": Decimal("2"), "points_possible": Decimal("10"), "grading_status": "finalized", "question_results": []}
        with patch("quizzes.services.grade_with_manual_review", return_value=result):
            finalize_attempt(attempt)
        self.assertTrue(Notification.objects.filter(recipient=self.teacher, title__contains="below 50%").exists())
