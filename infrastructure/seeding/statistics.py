from django.db import transaction
from django.utils import timezone

from assessments.models import Assignment, Submission
from quizzes.models import Quiz, QuizAttempt, QuizQuestion

"""Populate one demo course with graded ungraded and incomplete work"""
@transaction.atomic
def seed_statistics(courses, rosters, questions):
    section_key = "pre-algebra-a-101"
    course = courses[section_key]
    students = rosters[section_key]

    assignment, _ = Assignment.objects.get_or_create(
        course=course,
        title="Statistics Demo Assignment",
        defaults={"status": Assignment.Status.PUBLISHED, "points_possible": 100},
    )

    quiz, _ = Quiz.objects.get_or_create(
        course=course,
        title="Statistics Demo Quiz",
        defaults={"status": Quiz.Status.PUBLISHED},
    )
    
    QuizQuestion.objects.get_or_create(
        quiz=quiz, position=1,
        defaults={
            "question_template": questions[0],
            "template_variation": questions[0].variations.first(),
            "points_possible": 100,
        },
    )

    graded_count = len(students) // 2
    submitted_count = graded_count + len(students) // 4
    scores = (60, 70, 80, 90, 95)
    now = timezone.now()

    for index, student in enumerate(students[:submitted_count]):
        defaults = {}

        if index < graded_count:
            defaults = {
                "score": scores[index % len(scores)],
                "grading_status": Submission.GradingStatus.FINALIZED,
                "graded_at": now,
            }

        Submission.objects.get_or_create(
            assignment=assignment, student=student, defaults=defaults,
        )

    for student in students[:graded_count]:
        QuizAttempt.objects.get_or_create(
            quiz=quiz, student=student, attempt_number=1,
            defaults={
                "status": QuizAttempt.Status.SUBMITTED,
                "started_at": now,
                "submitted_at": now,
                "points_possible": 100,
            },
        )

    return {
        "assignments": 1,
        "quizzes": 1,
        "submissions": submitted_count,
        "quiz_attempts": graded_count,
    }
