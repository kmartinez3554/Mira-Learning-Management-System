
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from assessments.models import Assignment, Submission
from assessments.services import calculate_course_grade
from courses.models import Course, Enrollment


class GradesFeatureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.teacher = User.objects.create_user(
            email="grades_teacher@example.com",
            password="TestPassword123!",
            role="teacher",
        )

        cls.student = User.objects.create_user(
            email="grades_student@example.com",
            password="TestPassword123!",
            role="student",
        )

        cls.other_student = User.objects.create_user(
            email="grades_other@example.com",
            password="TestPassword123!",
            role="student",
        )
    
        cls.course = Course.objects.create(
            name="Grades Test Course",
            teacher=cls.teacher,
        )
        Enrollment.objects.create(
            course=cls.course,
            student=cls.student,
        )
        Enrollment.objects.create(
            course=cls.course,
            student=cls.other_student,
        )

        cls.assignment = Assignment.objects.create(
            course=cls.course,
            title="Test Assignment",
            points_possible=100,
            status=Assignment.Status.PUBLISHED,
        )

        cls.submission = Submission.objects.create(
            assignment=cls.assignment,
            student=cls.student,
            file="submissions/test.txt",
        )

    def test_teacher_can_open_grades_page(self):
        self.client.force_login(self.teacher)
        response = self.client.get(
            reverse("course_grades", args=[self.course.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Student Grades")

    def test_student_can_open_grades_page(self):
        self.client.force_login(self.student)
        response = self.client.get(
            reverse("course_grades", args=[self.course.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Assignment Grades")

    def test_teacher_can_save_grade_and_feedback(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse(
                "grade_submission",
                args=[self.course.id, self.submission.id],
            ),
            {
                "score": "85",
                "grading_status": "finalized",
                "feedback": "Great work on this assignment.",
            },
        )
        self.assertEqual(response.status_code, 302)

        self.submission.refresh_from_db()
        self.assertEqual(self.submission.score, Decimal("85"))
        self.assertEqual(
            self.submission.grading_status,
            Submission.GradingStatus.FINALIZED,
        )
        self.assertEqual(
            self.submission.feedback,
            "Great work on this assignment.",
        )

    def test_student_cannot_edit_grade(self):
        self.client.force_login(self.student)
        self.client.post(
            reverse(
                "grade_submission",
                args=[self.course.id, self.submission.id],
            ),
            {
                "score": "100",
                "grading_status": "finalized",
                "feedback": "Changed",
            },
        )
        self.submission.refresh_from_db()
        self.assertIsNone(self.submission.score)

    def test_teacher_can_change_assignment_points(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse(
                "grade_assignment_points",
                args=[self.course.id, self.assignment.id],
            ),
            {"points_possible": "90"},
        )
        self.assertEqual(response.status_code, 302)

        self.assignment.refresh_from_db()
        self.assertEqual(self.assignment.points_possible, 90)

    def test_grade_calculation(self):
        self.submission.score = Decimal("80")
        self.submission.grading_status = (
            Submission.GradingStatus.FINALIZED
        )
        self.submission.save()

        result = calculate_course_grade(
            self.course,
            self.student,
        )
        self.assertEqual(result["overall_grade"], Decimal("80.00"))

    def test_student_can_view_own_feedback(self):
        self.submission.feedback = "Helpful teacher feedback."
        self.submission.save()

        self.client.force_login(self.student)
        response = self.client.get(
            reverse(
                "assignment_feedback",
                args=[self.course.id, self.submission.id],
            )
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Helpful teacher feedback.")

    def test_student_cannot_view_another_students_feedback(self):
        self.client.force_login(self.other_student)
        response = self.client.get(
            reverse(
                "assignment_feedback",
                args=[self.course.id, self.submission.id],
            )
        )
        self.assertEqual(response.status_code, 302)

    def test_invalid_grade_is_rejected(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse(
                "grade_submission",
                args=[self.course.id, self.submission.id],
            ),
            {
                "score": "150",
                "grading_status": "finalized",
                "feedback": "",
            },
        )
        self.assertEqual(response.status_code, 400)

        self.submission.refresh_from_db()
        self.assertIsNone(self.submission.score)

    def test_long_feedback_has_full_feedback_link(self):
        self.submission.score = Decimal("85")
        self.submission.grading_status = (
            Submission.GradingStatus.FINALIZED
        )
        self.submission.feedback = "This is a detailed feedback message. " * 3
        self.submission.save()

        self.client.force_login(self.student)
        response = self.client.get(
            reverse("course_grades", args=[self.course.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "View full feedback")
