from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from courses.models import Course, Enrollment
from courses.services import assignments_awaiting_grading
from quizzes.models import Quiz, QuizAttempt

from .models import Assignment, Submission
from .services import (
    calculate_class_average,
    calculate_class_grade_stats,
    calculate_course_grade,
)


class GradeEligibilityTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.teacher = User.objects.create_user(
            email='teacher@example.com', role='teacher',
        )
        self.student = User.objects.create_user(
            email='student@example.com', role='student',
        )
        self.course = Course.objects.create(name='Algebra', teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)
        self.assignment = Assignment.objects.create(
            course=self.course, title='Graded work', status=Assignment.Status.PUBLISHED,
            points_possible=100,
        )
        self.submission = Submission.objects.create(
            assignment=self.assignment, student=self.student,
            grading_status=Submission.GradingStatus.FINALIZED, score=60,
        )

    def test_only_finalized_assignments_count_toward_grades(self):
        for status in (
            Submission.GradingStatus.PENDING,
            Submission.GradingStatus.REVIEW,
            Submission.GradingStatus.EXCUSED,
        ):
            assignment = Assignment.objects.create(
                course=self.course, title=status, status=Assignment.Status.PUBLISHED,
                points_possible=100,
            )
            Submission.objects.create(
                assignment=assignment, student=self.student,
                grading_status=status, score=100,
            )

        grade = calculate_course_grade(self.course, self.student)
        self.assertEqual(grade['overall_grade'], Decimal('60.00'))
        self.assertEqual(calculate_class_average(self.course)['class_average'], 60)
        self.assertEqual(calculate_class_grade_stats(self.course)['class_average'], 60)

    def test_best_completed_quiz_grade_counts_toward_course_grade(self):
        quiz = Quiz.objects.create(
            course=self.course, title='Quiz', status=Quiz.Status.PUBLISHED, weight=100,
        )
        QuizAttempt.objects.create(
            quiz=quiz, student=self.student, attempt_number=1,
            status=QuizAttempt.Status.SUBMITTED,
            grading_status=QuizAttempt.GradingStatus.FINALIZED,
            score=6, points_possible=10,
        )
        QuizAttempt.objects.create(
            quiz=quiz, student=self.student, attempt_number=2,
            status=QuizAttempt.Status.SUBMITTED,
            grading_status=QuizAttempt.GradingStatus.FINALIZED,
            score=8, points_possible=10,
        )
        QuizAttempt.objects.create(
            quiz=quiz, student=self.student, attempt_number=3,
            status=QuizAttempt.Status.IN_PROGRESS,
            points_possible=10,
        )

        # The assignment is 60% and the best completed quiz is 80%, equally weighted.
        grade = calculate_course_grade(self.course, self.student)
        self.assertEqual(grade['overall_grade'], Decimal('70.00'))

        # Class average reports assignment grades even when quizzes are graded.
        self.assertEqual(calculate_class_average(self.course)['class_average'], 60)

    def test_pending_and_review_submissions_appear_in_grading_queue(self):
        awaiting_grading = []

        for status, score in (
            (Submission.GradingStatus.PENDING, None),
            (Submission.GradingStatus.REVIEW, 40),
        ):
            assignment = Assignment.objects.create(
                course=self.course, title=status, status=Assignment.Status.PUBLISHED,
            )
            submission = Submission.objects.create(
                assignment=assignment, student=self.student,
                grading_status=status, score=score,
            )
            awaiting_grading.append(submission)

        self.assertCountEqual(
            assignments_awaiting_grading(self.course), awaiting_grading,
        )
