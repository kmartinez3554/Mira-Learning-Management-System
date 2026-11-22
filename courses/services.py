from django.contrib.auth import get_user_model
from django.db.models import Count, Q

from assessments.models import Assignment, Submission

from .models import Enrollment


def count_enrolled_students(course):
    """Return the size of the current course roster"""
    return Enrollment.objects.filter(course=course).count()


"""Count missing student submissions for published assignments and overdue work"""
def count_incomplete_assignments(course):
    assignments = Assignment.objects.filter(
        course=course, status=Assignment.Status.PUBLISHED,
    )

    students = Enrollment.objects.filter(course=course).values('student_id')

    submitted_count = Submission.objects.filter(
        assignment__in=assignments, student_id__in=students,
    ).count()
    return assignments.count() * students.count() - submitted_count


def assignments_awaiting_grading(course):
    students = Enrollment.objects.filter(course=course).values('student_id')

    submissions = Submission.objects.filter(
        assignment__course=course,
        student_id__in=students,
        grading_status__in=[
            Submission.GradingStatus.PENDING,
            Submission.GradingStatus.REVIEW,
        ],
    ).exclude(
        assignment__status=Assignment.Status.DRAFT,
    ).select_related('assignment', 'student').order_by('submitted_at', 'pk')

    return submissions

# Return each enrolled student missing published work
def students_with_incomplete_assignments(course):
    assignments = Assignment.objects.filter(
        course=course, status=Assignment.Status.PUBLISHED,
    )
    return get_user_model().objects.filter(enrollments__course=course).annotate(
        submitted_count=Count('submissions', filter=Q(submissions__assignment__in=assignments)),
    ).filter(submitted_count__lt=assignments.count()).order_by('last_name', 'first_name', 'email')


def incomplete_assignment_details(course):
    """Return one row for each enrolled student's missing published assignment."""
    students = [
        enrollment.student for enrollment in course.enrollments.select_related('student').order_by(
            'student__last_name', 'student__first_name', 'student__email',
        )
    ]
    assignments = list(course.assignments.filter(status=Assignment.Status.PUBLISHED))
    submitted = set(Submission.objects.filter(
        assignment__in=assignments, student_id__in=[student.pk for student in students],
    ).values_list('student_id', 'assignment_id'))

    # Compare the roster with existing submissions without querying for each pair.
    missing = []
    for student in students:
        for assignment in assignments:
            if (student.pk, assignment.pk) not in submitted:
                missing.append({'student': student, 'assignment': assignment})
    return missing
