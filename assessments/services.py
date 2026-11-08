from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Sum

from courses.models import Enrollment
from .models import Submission

TARGET_GRADE = Decimal('70')

""" Calculates students over all course grade """
def calculate_course_grade(course, student):
    submissions = Submission.objects.filter(
        assignment__course = course,
        student = student,
        score__isnull = False
    )

    totals = submissions.aggregate(
        earned = Sum('score'),
        possible = Sum('assignment__points_possible')
    )

    earned_points = totals['earned'] or 0
    possible_points = totals['possible'] or 0

    overall_grade = None 

    if possible_points > 0:
        overall_grade = round(
            earned_points / possible_points * 100, 2
        )

    return{
        'overall_grade': overall_grade,
        'earned_points': earned_points,
        'possible_points': possible_points,
    }

"""Return assignment-only class statistics for currently enrolled students

 TThis includes stats for percentiles, class average, and then graded student counts
"""
def calculate_class_grade_stats(course, *, include_students=False):
    students = Enrollment.objects.filter(course=course).values('student_id')

    totals = Submission.objects.filter(
        assignment__course=course,
        student_id__in=students,
        score__isnull=False,
    ).order_by().values('student_id').annotate(
        earned=Sum('score'), 
        possible=Sum('assignment__points_possible'),
    )

    student_grades = {
        total['student_id']: round(total['earned'] / total['possible'] * 100, 2)
        for total in totals if total['possible'] > 0
    }
    grades = sorted(student_grades.values())

    percentiles = dict.fromkeys((75, 50, 25, 10))
    
    class_average = None
    
    if grades:
        class_average = round(sum(grades) / len(grades), 2)
        for percentile in percentiles:
            position = Decimal(len(grades) - 1) * percentile / 100
            
            lower_index = int(position)
            
            upper_index = min(lower_index + 1, len(grades) - 1)
            
            fraction = position - lower_index
            
            percentiles[percentile] = round(
                grades[lower_index]
                + (grades[upper_index] - grades[lower_index]) * fraction,
                2,
            )

    stats = {
        'class_average': class_average,
        'graded_student_count': len(grades),
        'percentiles': percentiles,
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


def calculate_class_average(course):
    stats = calculate_class_grade_stats(course)
    
    return {
        'class_average': stats['class_average'],
        'graded_student_count': stats['graded_student_count'],
    }
