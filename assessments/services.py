from django.db.models import Sum

from courses.models import Enrollment
from .models import Submission

""" Calculates students over all course grade. Currently only calculates graded assignments. Need to implement quiz grades. """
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

"""Calculates class average for teacher's course dashboard """
def calculate_class_average(course):
    enrollments = Enrollment.objects.filter(
        course = course
    ).select_related('student')

    student_grades = []

    for enrollment in enrollments:
        grade_data = calculate_course_grade(
            course,
            enrollment.student
        )

        overall_grade = grade_data['overall_grade']

        if overall_grade is not None:
            student_grades.append(overall_grade)

    if not student_grades:
        return{
            'class_average': None,
            'graded_student_count': 0,
        }
    
    class_average = round(
        sum(student_grades) / len(student_grades), 2
    )

    return{
        'class_average': class_average,
        'graded_student_count': len(student_grades),
    }