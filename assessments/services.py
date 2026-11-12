from decimal import Decimal
from bisect import bisect_right
from statistics import median

from django.contrib.auth import get_user_model
from django.db.models import Sum

from courses.models import Enrollment
from quizzes.models import Quiz, QuizAttempt
from .models import Assignment, Submission

TARGET_GRADE = Decimal('70')

"""Summarize one percentage per student using linear percentile interpolation.

    Math references I used:
    - For n sorted grades and percentile p, the zero-based position
      is (n - 1) * p / 100. Make buckets using quantiles so if someone gets 64 percent they get sorted into the 60% bucket.
      https://numpy.org/doc/stable/reference/generated/numpy.quantile.html#notes
    - Mean is sum(grades) / n. Median uses Python's statistics.median
      https://docs.python.org/3.14/library/statistics.html#statistics.mean
      https://docs.python.org/3.14/library/statistics.html#statistics.median
    - bisect_right puts a grade equal to a bucket boundary into the higher bucket, so 70 belongs to the 70 percent to under 80% band.
      https://docs.python.org/3.14/library/bisect.html#bisect.bisect_right

    This function uses 60/70/80/90 bucket boundaries and two-decimal rounding.
    """
def calculate_grade_distribution(percentages):
    
    grades = sorted(percentages)
    percentiles = dict.fromkeys((75, 50, 25, 10))
    bands = [
        {'label': label, 'count': 0, 'percent': 0}
        for label in ('Below 60%', '60% to under 70%', '70% to under 80%', '80% to under 90%', '90% and above')
    ]
    if grades:
        for percentile in percentiles:
            position = Decimal(len(grades) - 1) * percentile / 100
            
            lower = int(position)
            upper = min(lower + 1, len(grades) - 1)

            percentiles[percentile] = round(
                grades[lower] + (grades[upper] - grades[lower]) * (position - lower), 2,
            )

        for grade in grades:
            bands[bisect_right((60, 70, 80, 90), grade)]['count'] += 1

        for band in bands:
            band['percent'] = round(band['count'] / len(grades) * 100, 2)

    return {
        'student_count': len(grades),
        'mean': round(sum(grades) / len(grades), 2) if grades else None,
        'median': round(median(grades), 2) if grades else None,
        'percentiles': percentiles,
        'bands': bands,
    }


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


def calculate_class_grade_stats(course, *, include_students=False):
    students = Enrollment.objects.filter(course=course).values('student_id')

    totals = Submission.objects.filter(
        assignment__course=course,
        assignment__points_possible__gt=0,
        student_id__in=students,
        score__isnull=False,
    ).exclude(
        assignment__status=Assignment.Status.DRAFT,
    ).order_by().values('student_id').annotate(
        earned=Sum('score'), 
        possible=Sum('assignment__points_possible'),
    )

    student_grades = {
        total['student_id']: round(total['earned'] / total['possible'] * 100, 2)
        for total in totals if total['possible'] > 0
    }
    distribution = calculate_grade_distribution(student_grades.values())

    stats = {
        'class_average': distribution['mean'],
        'graded_student_count': distribution['student_count'],
        'percentiles': distribution['percentiles'],
    }
    if include_students:
        student_ids = [
            student_id for student_id, grade in student_grades.items()
            if grade < TARGET_GRADE
        ]
        below_target_students = get_user_model().objects.filter(
            pk__in=student_ids,
        ).order_by('last_name', 'first_name', 'email')
        
        stats['below_target_students'] = [
            {'student': student, 'grade': student_grades[student.pk]}
            for student in below_target_students
        ]
    return stats


def calculate_course_grade_distribution(course):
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

    return calculate_grade_distribution(grades)


def calculate_class_average(course):
    distribution = calculate_course_grade_distribution(course)
    return {
        'class_average': distribution['mean'],
        'graded_student_count': distribution['student_count'],
    }
