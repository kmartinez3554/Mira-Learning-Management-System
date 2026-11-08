from django.db.models import Q
from django.utils import timezone

from courses.models import Enrollment
from .models import Quiz, QuizAttempt

"""Cournt student-quiz pairs still awaiting a submission while the quiz is open"""
def count_quizzes_awaiting_completion(course, *, as_of=None):

    if as_of is None:
        as_of = timezone.now()

    quizzes = Quiz.objects.filter(
        course=course, status=Quiz.Status.PUBLISHED,
    ).filter(Q(due_at__gt=as_of) | Q(due_at__isnull=True))

    students = Enrollment.objects.filter(course=course).values('student_id')
    
    completed_count = QuizAttempt.objects.filter(
        quiz__in=quizzes,
        student_id__in=students,
        status=QuizAttempt.Status.SUBMITTED,
    ).order_by().values('quiz_id', 'student_id').distinct().count()
    
    return quizzes.count() * students.count() - completed_count
