from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from assessments.models import Assignment, Submission
from autograder.grader import grade_quiz
from quizzes.models import Quiz, QuizAttempt, QuizQuestion, QuizQuestionTiming
from quizzes.services import snapshot_question_results
from question_bank.models import QuestionTemplate

DEMO_QUIZ_TITLES = {
    'Statistics Demo Quiz': 'Addition Basics',
    'Statistics Quiz Results Demo': 'Linear Equations and Everyday Math',
    'Statistics Closed Quiz Demo': 'Multiplication, Functions, and Exponents',
}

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

        # Rename existing demo quizzes in place so reruns keep their work and URLs.
        for old_title, new_title in DEMO_QUIZ_TITLES.items():
            course.quizzes.filter(title=old_title).update(title=new_title)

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
    if assignment.due_at is None:
        assignment.due_at = timezone.now() + timedelta(days=7)
        assignment.save(update_fields=['due_at', 'updated_at'])

    quiz, _ = Quiz.objects.get_or_create(
        course=course,
        title="Addition Basics",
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
    correct_answers, incorrect_answers = _demo_answers(quiz_questions)

    for index, student in enumerate(students[:graded_count]):
        if student.pk in existing_attempt_students:
            continue

        # Alternate correct and incorrect work; the grader calculates the score.
        answers = (correct_answers if index % 2 == 0 else incorrect_answers).copy()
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
    bank = {
        template.source_reference['question_id']: template
        for template in QuestionTemplate.objects.filter(source_reference__question_id__in=[
            'CA-MC-01', 'CA-AR-03', 'CA-MC-03', 'CA-AR-04',
        ])
    }
    processed = 0
    now = timezone.now()

    for title, status, due_at, selected in (
        (
            'Linear Equations and Everyday Math', Quiz.Status.PUBLISHED, None,
            [templates[0], bank['CA-MC-01'], bank['CA-AR-03']],
        ),
        (
            'Multiplication, Functions, and Exponents', Quiz.Status.CLOSED, now - timedelta(days=1),
            [templates[1], bank['CA-MC-03'], bank['CA-AR-04']],
        ),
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
        correct_answers, incorrect_answers = _demo_answers(questions)

        for index, student in enumerate(students):
            # Groups 7-9 have no attempt, so incomplete-work statistics have examples too.
            group = index % 10

            if group > 6:
                continue

            answers = correct_answers.copy()

            if group in (1, 5):
                for key in keys[:2]:
                    answers[key] = incorrect_answers[key]
            elif group == 2:
                answers[keys[2]] = ''
            elif group == 6:
                answers = {keys[0]: correct_answers[keys[0]]}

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
                retake_answers = correct_answers.copy()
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


def _demo_answers(questions):
    """Build correct and deliberately incorrect answers from the saved answer keys."""
    correct = {}
    incorrect = {}

    for question in questions:
        key = str(question.pk)
        answer_key = question.template_variation.correct_answer
        answer = str(answer_key.get('ans', answer_key.get('value')))
        correct[key] = answer

        if question.question_template.problem_type == QuestionTemplate.ProblemType.ARITHMETIC:
            incorrect[key] = str(Decimal(answer) + 1)
        elif question.question_template.problem_type == QuestionTemplate.ProblemType.TRUE_FALSE:
            incorrect[key] = 'False' if answer.casefold() == 'true' else 'True'
        else:
            incorrect[key] = 'A' if answer != 'A' else 'B'

    return correct, incorrect


def _seed_question_timings(course, students):
    """Add synthetic timings to submitted Statistics demo work, including existing attempts."""
    student_positions = {student.pk: index for index, student in enumerate(students)}

    attempts = QuizAttempt.objects.filter(
        quiz__course=course,
        quiz__title__in=DEMO_QUIZ_TITLES.values(),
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
                    # Give each student a distinct time instead of repeating three values.
                    'seconds': 30 * question.position + 7 * student_positions[attempt.student_id],
                    'visit_count': 1,
                },
            )
