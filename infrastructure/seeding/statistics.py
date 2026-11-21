from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from assessments.models import Assignment, Submission
from autograder.grader import grade_quiz
from quizzes.models import Quiz, QuizAttempt, QuizQuestion, QuizQuestionTiming
from quizzes.services import snapshot_question_results

"""Populate Kelly O'Brien's demo courses without replacing student work."""
@transaction.atomic
def seed_statistics(courses, rosters, questions):

    totals = {
        'assignments': 0,
        'quizzes': 0,
        'submissions': 0,
        'quiz_attempts': 0,
    }

    for section_key, course in courses.items():
        if course.teacher.email != 'kelly.obrien@example.com':
            continue

        counts = _seed_course_statistics(course, rosters[section_key], questions)

        for name, count in counts.items():
            totals[name] += count

    totals['questions'] = 0

    return totals


def _seed_course_statistics(course, students, question_templates):
    """Apply the same small set of demo scenarios to one course's own roster."""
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

    quiz_question, _ = QuizQuestion.objects.get_or_create(
        quiz=quiz, position=1,
        defaults={
            "question_template": question_templates[0],
            "template_variation": question_templates[0].variations.first(),
            "points_possible": 100,
        },
    )

    quiz_questions = list(quiz.questions.select_related(
        'question_template', 'template_variation',
    ).order_by('position', 'pk'))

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

    # Keep existing attempts intact, including old records with empty answers.
    existing_attempt_students = set(
        quiz.attempts.filter(attempt_number=1).values_list('student_id', flat=True)
    )

    for index, student in enumerate(students[:graded_count]):
        if student.pk in existing_attempt_students:
            continue

        # Answers are stored by QuizQuestion ID like a student's submission.
        # Alternating answers give this  quiz both correct andincorrect responses. The auto grader gives the  score.
        answer = 'True' if index % 2 == 0 else 'False'
        answers = {str(quiz_question.pk): answer}
        result = grade_quiz(quiz, answers, questions=quiz_questions)
        finalized = result['grading_status'] == QuizAttempt.GradingStatus.FINALIZED

        QuizAttempt.objects.get_or_create(
            quiz=quiz, student=student, attempt_number=1,
            defaults={
                "status": QuizAttempt.Status.SUBMITTED,
                "started_at": now,
                "submitted_at": now,
                "answers": answers,
                "question_results": snapshot_question_results(quiz_questions, answers, result),
                "score": result['score'],
                "points_possible": result['points_possible'],
                "grading_status": result['grading_status'],
                "graded_at": now if finalized else None,
            },
        )

    quiz_attempts = seed_quiz_statistics(course, students, question_templates)
    _seed_question_timings(course, students)

    return {
        "assignments": 1,
        "quizzes": 3,
        "submissions": submitted_count,
        "quiz_attempts": graded_count + quiz_attempts,
    }

"""Add separate demo quizzes without overwriting previous student activity."""
def seed_quiz_statistics(course, students, templates):
    selected = [templates[0], templates[2], templates[4]]
    processed = 0
    now = timezone.now()

    for title, status, due_at in (
        ('Statistics Quiz Results Demo', Quiz.Status.PUBLISHED, None),
        ('Statistics Closed Quiz Demo', Quiz.Status.CLOSED, now - timedelta(days=1)),
    ):
        quiz, _ = Quiz.objects.get_or_create(
            course=course, title=title,
            defaults={'status': status, 'due_at': due_at, 'attempts_allowed': 2},
        )
        demo_time = quiz.due_at - timedelta(hours=1) if quiz.due_at else now
        questions = []

        for position, template in enumerate(selected, start=1):
            variation = template.variations.first()
            question, _ = QuizQuestion.objects.get_or_create(
                quiz=quiz, position=position,
                defaults={
                    'question_template': template, 'template_variation': variation,
                    'points_possible': 25,
                },
            )
            questions.append(question)

        keys = [str(question.pk) for question in questions]

        for index, student in enumerate(students):
            # Groups 7-9 have no attempt, so incomplete-work statistics have examples too.
            group = index % 10

            if group > 6:
                continue

            answers = dict(zip(keys, ('True', 'B', '15')))

            if group == 1:
                answers[keys[0]] = 'False'
                answers[keys[1]] = 'A'
            elif group == 2:
                answers[keys[2]] = ''
            elif group == 5:
                answers[keys[0]] = 'False'
                answers[keys[1]] = 'A'
            elif group == 6:
                answers = {keys[0]: 'True'}

            result = grade_quiz(quiz, answers, questions=questions)
            attempt_status = QuizAttempt.Status.SUBMITTED

            if group == 6 and status == Quiz.Status.PUBLISHED:
                attempt_status = QuizAttempt.Status.IN_PROGRESS

            finalized = attempt_status == QuizAttempt.Status.SUBMITTED

            QuizAttempt.objects.get_or_create(
                quiz=quiz, student=student, attempt_number=1,
                defaults={
                    'status': attempt_status,
                    'answers': answers,
                    'question_results': snapshot_question_results(questions, answers, result) if finalized else None,
                    'score': result['score'] if finalized else None,
                    'points_possible': result['points_possible'],
                    'grading_status': result['grading_status'] if finalized else QuizAttempt.GradingStatus.PENDING,
                    'started_at': demo_time - timedelta(minutes=10),
                    'submitted_at': demo_time if attempt_status == QuizAttempt.Status.SUBMITTED else None,
                    'graded_at': demo_time if finalized else None,
                },
            )
            processed += 1

            if group == 5:
                # Better 2nd attempt for retake
                retake_answers = dict(zip(keys, ('True', 'B', '15')))
                retake = grade_quiz(quiz, retake_answers, questions=questions)

                QuizAttempt.objects.get_or_create(
                    quiz=quiz, student=student, attempt_number=2,
                    defaults={
                        'status': QuizAttempt.Status.SUBMITTED,
                        'answers': retake_answers,
                        'question_results': snapshot_question_results(questions, retake_answers, retake),
                        'score': retake['score'],
                        'points_possible': retake['points_possible'],
                        'grading_status': retake['grading_status'],
                        'started_at': demo_time,
                        'submitted_at': demo_time,
                        'graded_at': demo_time,
                    },
                )
                processed += 1

    return processed


def _seed_question_timings(course, students):
    """Add synthetic timings to submitted Statistics demo work, including existing attempts."""
    attempts = QuizAttempt.objects.filter(
        quiz__course=course,
        quiz__title__in=[
            'Statistics Demo Quiz', 'Statistics Quiz Results Demo', 'Statistics Closed Quiz Demo',
        ],
        student__in=students,
        status=QuizAttempt.Status.SUBMITTED,
    ).select_related('quiz').prefetch_related('quiz__questions')

    for attempt in attempts:
        for question in attempt.quiz.questions.all():
            # Leave a few samples missing to demonstrate that missing time is excluded.
            if (attempt.student_id + question.position) % 5 == 0:
                continue

            QuizQuestionTiming.objects.get_or_create(
                attempt=attempt, question=question,
                defaults={
                    'seconds': 30 * question.position + 10 * (attempt.student_id % 3),
                    'visit_count': 1,
                },
            )
