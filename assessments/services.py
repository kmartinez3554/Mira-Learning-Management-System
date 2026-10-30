
from decimal import Decimal

from courses.models import Enrollment
from quizzes.models import Quiz, QuizAttempt
from .models import Submission


def calculate_course_grade(course, student):
    earned = Decimal("0")
    possible = Decimal("0")

    # Count finalized assignment grades.
    submissions = Submission.objects.filter(
        assignment__course=course,
        student=student,
        score__isnull=False,
    ).select_related("assignment")

    for submission in submissions:
        if submission.assignment.status == "draft":
            continue

        points = Decimal(submission.assignment.points_possible)
        if points <= 0:
            continue

        earned += submission.score
        possible += points

    # Count the best finalized attempt per quiz.
    quizzes = Quiz.objects.filter(
        course=course
    ).exclude(status=Quiz.Status.DRAFT)

    for quiz in quizzes:
        attempts = QuizAttempt.objects.filter(
            quiz=quiz,
            student=student,
            grading_status=QuizAttempt.GradingStatus.FINALIZED,
            score__isnull=False,
            points_possible__gt=0,
        )

        best_percentage = None

        for attempt in attempts:
            percentage = attempt.score / attempt.points_possible

            if best_percentage is None or percentage > best_percentage:
                best_percentage = percentage

        if best_percentage is not None and quiz.weight > 0:
            weight = Decimal(quiz.weight)
            earned += best_percentage * weight
            possible += weight

    overall_grade = None

    if possible > 0:
        overall_grade = round(earned / possible * 100, 2)

    return {
        "overall_grade": overall_grade,
        "earned_points": round(earned, 2),
        "possible_points": round(possible, 2),
    }


def calculate_class_average(course):
    enrollments = Enrollment.objects.filter(
        course=course
    ).select_related("student")

    grades = []

    for enrollment in enrollments:
        result = calculate_course_grade(
            course,
            enrollment.student
        )

        if result["overall_grade"] is not None:
            grades.append(result["overall_grade"])

    return {
        "class_average": (
            round(sum(grades) / len(grades), 2)
            if grades else None
        ),
        "graded_student_count": len(grades),
    }
