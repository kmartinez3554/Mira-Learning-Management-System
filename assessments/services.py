from django.db.models import Sum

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