import json
import logging
from decimal import Decimal
from statistics import median

from django.db import transaction
from django.db.models import Prefetch, Q
from django.utils import timezone

from assessments.services import calculate_grade_distribution
from autograder.manual_review import grade_with_manual_review
from courses.models import Enrollment
from .models import Quiz, QuizAttempt, QuizQuestionTiming
from notifications import events as notify_events

logger = logging.getLogger(__name__)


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

"""Gathers participation metrics for the students on quizzes: studentts, submitted count, in progress, not started, completion percent."""
def _participation(students, attempts):
    # Group attempts by student ID. setdefault creates an empty list the first time an ID appears then appendss that student's attempts.
    attempts_by_student = {}
    for attempt in attempts:
        attempts_by_student.setdefault(attempt.student_id, []).append(attempt)

    rows = []
    for student in students:
        # Start from the roster so students with no attempts are included too
        student_attempts = attempts_by_student.get(student.pk, [])

        submitted = [
            attempt for attempt in student_attempts
            if attempt.status == QuizAttempt.Status.SUBMITTED
        ]

        # Only compare grades that are finalized and have a valid denominator.
        finalized = [
            attempt for attempt in submitted
            if attempt.grading_status == QuizAttempt.GradingStatus.FINALIZED
            and attempt.score is not None and attempt.points_possible > 0
        ]

        rows.append({
            'student': student,
            'completed': bool(submitted),
            # A submitted attempt counts as completed even during a retake.
            'in_progress': not submitted and any(
                attempt.status == QuizAttempt.Status.IN_PROGRESS for attempt in student_attempts
            ),
            # Callers supply attempts ordered by attempt number, then ID.
            'first_attempt': submitted[0] if submitted else None,
            # Compare percentages rather than raw points to select the best grade.
            'best_attempt': max(
                finalized, key=lambda attempt: attempt.score / attempt.points_possible,
            ) if finalized else None,
        })

    completed = sum(row['completed'] for row in rows)
    in_progress = sum(row['in_progress'] for row in rows)

    return {
        'students': rows,
        'submitted_count': completed,
        'in_progress_count': in_progress,
        # These three participation groups do not overlap.
        'not_started_count': len(students) - completed - in_progress,
        # A class with no students gets None instead of 0 percent.
        'completion_percent': round(completed / len(students) * 100, 2) if students else None,
        'incomplete_students': [row for row in rows if not row['completed']],
    }

"""Count each currently enrolled student once, including students without attempts."""
def get_quiz_participation(quiz):
    students = [enrollment.student for enrollment in quiz.course.enrollments.select_related('student')]
    attempts = quiz.attempts.order_by('attempt_number', 'pk')
    return _participation(students, attempts)

"""Copy the question definitions and results used to grade this submission."""
def snapshot_question_results(questions, answers, grading):
    grades_by_question = {}
    for grade in grading['question_results']:
        grades_by_question[grade['question_id']] = grade

    saved_results = []

    for question in questions:
        saved = dict(grades_by_question[question.pk])
        answer = answers.get(question.pk, answers.get(str(question.pk), ''))

        saved['question'] = {
            'id': question.pk,
            'template_id': question.question_template_id,
            'variation_id': question.template_variation_id,
            'position': question.position,
            'text': question.template_variation.rendered_question,
            'topic': question.question_template.topic,
            'problem_type': question.question_template.problem_type,
            'points_possible': question.points_possible,
            'correct_answer': question.template_variation.correct_answer,
        }
        saved['answer'] = str(answer).strip() if answer is not None else ''

        # JSON cannot store Decimal values directly. Strings preserve exact points.
        if saved['points_awarded'] is not None:
            saved['points_awarded'] = str(saved['points_awarded'])

        saved_results.append(saved)

    return saved_results


def _question_analysis(attempts):
    """Summarize recorded first-submission results without grading them again."""
    rows = {}
    version_counts = {}

    for attempt in attempts:
        if attempt.grading_status == QuizAttempt.GradingStatus.ERROR:
            continue

        for saved in attempt.question_results or []:
            question = saved['question']

            # Keep different recorded definitions separate, even if the question ID
            # is the same. Later edits must not merge incompatible point values.
            question_key = json.dumps(question, sort_keys=True)

            if question_key not in rows:
                question_id = question['id']
                version_counts[question_id] = version_counts.get(question_id, 0) + 1
                rows[question_key] = {
                    'question': question,
                    'version': version_counts[question_id],
                    'correct': 0, 'incorrect': 0, 'blank': 0,
                    'pending': 0, 'manual': 0, 'partial': 0,
                    'earned': Decimal('0'), 'graded_count': 0,
                    'average_points': None,
                    'response_count': 0, 'classified_count': 0,
                }

            row = rows[question_key]
            answer = saved['answer']
            points = saved['points_awarded']
            row['response_count'] += 1

            if not answer:
                row['blank'] += 1

            if saved['is_correct'] is not None and not saved['needs_review'] and not saved.get('manual_reviewed'):
                row['classified_count'] += 1

            if saved['needs_review']:
                row['pending'] += 1
            elif saved.get('manual_reviewed'):
                row['manual'] += 1
                if points is not None and 0 < Decimal(points) < question['points_possible']:
                    row['partial'] += 1
            elif saved['is_correct']:
                row['correct'] += 1
            elif answer:
                row['incorrect'] += 1

            if points is not None:
                row['earned'] += Decimal(points)
                row['graded_count'] += 1

    for row in rows.values():
        row['multiple_versions'] = version_counts[row['question']['id']] > 1

        # Each recorded response comes from one student's first submission.
        # Only show correctness rates when every response has an automatic result.
        row['has_correctness'] = row['classified_count'] == row['response_count']
        row['blank_percent'] = round(row['blank'] / row['response_count'] * 100, 1)
        row['correct_percent'] = None
        row['incorrect_percent'] = None

        if row['has_correctness']:
            row['correct_percent'] = round(row['correct'] / row['response_count'] * 100, 1)
            row['incorrect_percent'] = round(row['incorrect'] / row['response_count'] * 100, 1)

        if row['graded_count']:
            row['average_points'] = round(row['earned'] / row['graded_count'], 2)

    def question_sort_order(row):
        missed_answers = row['incorrect'] + row['blank']
        question = row['question']
        return -missed_answers, question['position'], question['id'], row['version']

    question_rows = list(rows.values())
    question_rows.sort(key=question_sort_order)

    return question_rows


def calculate_course_quiz_statistics(course, *, as_of=None, quiz_id=None):
    """Finalize expired work, then summarize currently enrolled students' first submissions."""
    if as_of is None:
        as_of = timezone.now()

    students = [
        enrollment.student for enrollment in course.enrollments.select_related('student').order_by(
            'student__last_name', 'student__first_name', 'student__email',
        )
    ]

    student_ids = [student.pk for student in students]

    auto_submit_expired(QuizAttempt.objects.filter(
        quiz__course=course, student_id__in=student_ids,
        quiz__due_at__lte=as_of, status=QuizAttempt.Status.IN_PROGRESS,
    ).exclude(quiz__status=Quiz.Status.DRAFT).select_related('quiz'), as_of=as_of)

    quizzes = course.quizzes.exclude(status=Quiz.Status.DRAFT).prefetch_related(
        Prefetch('attempts', queryset=QuizAttempt.objects.filter(
            student_id__in=student_ids,
        ).order_by('attempt_number', 'pk')),
    )

    if quiz_id is not None:
        quizzes = quizzes.filter(pk=quiz_id)

    statistics = []

    for quiz in quizzes:
        attempts = list(quiz.attempts.all())
        participation = _participation(students, attempts)
        submitted_attempts = [
            attempt for attempt in attempts
            if attempt.status == QuizAttempt.Status.SUBMITTED
        ]

        first_attempts = [
            row['first_attempt'] for row in participation['students'] if row['first_attempt']
        ]

        percentages = [
            round(attempt.score / attempt.points_possible * 100, 2)
            for attempt in first_attempts
            if attempt.grading_status == QuizAttempt.GradingStatus.FINALIZED
            and attempt.score is not None and attempt.points_possible > 0
        ]

        question_rows = _question_analysis(first_attempts)
        
        statistics.append({
            'quiz': quiz,
            'is_open': quiz.status == Quiz.Status.PUBLISHED and (
                quiz.due_at is None or quiz.due_at > as_of
            ),
            **participation,
            'results': calculate_grade_distribution(percentages),
            'first_ungraded_count': len(first_attempts) - len(percentages),
            # Grading workload includes submitted retakes, unlike the results sample.
            'pending_grading_count': sum(
                attempt.grading_status == QuizAttempt.GradingStatus.PENDING
                for attempt in submitted_attempts
            ),
            'grading_error_count': sum(
                attempt.grading_status == QuizAttempt.GradingStatus.ERROR
                for attempt in submitted_attempts
            ),
            'questions': question_rows,
            'question_time_stats': calculate_question_time_stats(
                course, quiz, attempt_ids=[attempt.pk for attempt in first_attempts],
            ),
            'question_results_count': sum(
                bool(attempt.question_results)
                and attempt.grading_status != QuizAttempt.GradingStatus.ERROR
                for attempt in first_attempts
            ),
        })

    return statistics

"""Submit a quiz and grade it using auto-grader. Written questions remain pending until teacher review."""
@transaction.atomic
def finalize_attempt(attempt):
    

    attempt.refresh_from_db(from_queryset=QuizAttempt.objects.select_for_update())

    # Do not submit an attempt that was already submitted.
    if attempt.status == QuizAttempt.Status.SUBMITTED:
        return

    # Expired attempts must not accrue time after the quiz deadline.
    stopped_at = timezone.now()
    if attempt.quiz.due_at is not None:
        stopped_at = min(stopped_at, attempt.quiz.due_at)
    close_open_segment(attempt, as_of=stopped_at)

    # Get the student's saved answers.
    student_answers = attempt.answers or {}

    # Get any existing teacher-awarded grades.
    manual_grades = attempt.manual_grades or {}
    questions = list(attempt.quiz.questions.select_related(
        'question_template', 'template_variation',
    ).order_by('position', 'pk'))

    try:
        # Use the auto-grader and manual-review system.
        result = grade_with_manual_review(
            attempt.quiz,
            student_answers,
            manual_grades,
            questions=questions,
        )

        # Save the breakdown from the same question objects used by the grader.
        attempt.question_results = snapshot_question_results(
            questions, student_answers, result,
        )

        # Store results
        attempt.score = result["score"]
        attempt.points_possible = result["points_possible"]
        attempt.grading_status = result["grading_status"]

        # Record the grading time only if finalized.
        if result["grading_status"] == "finalized":
            attempt.graded_at = timezone.now()
        else:
            attempt.graded_at = None

    except ValueError:
        logger.exception(
            "Quiz grading failed for quiz_id=%s attempt_id=%s",
            attempt.quiz_id,
            attempt.id,
        )

        attempt.question_results = None
        attempt.score = None
        attempt.grading_status = QuizAttempt.GradingStatus.ERROR
        attempt.graded_at = None

    # Mark the attempt as submitted.
    attempt.status = QuizAttempt.Status.SUBMITTED
    attempt.submitted_at = attempt.submitted_at or timezone.now()

    # Saveto the database.
    attempt.save(update_fields=[
        "question_results",
        "score",
        "points_possible",
        "grading_status",
        "graded_at",
        "status",
        "submitted_at",
    ])


    if attempt.grading_status == QuizAttempt.GradingStatus.FINALIZED:
        notify_events.check_failing(attempt.quiz.course, attempt.student)


def auto_submit_expired(attempts, *, as_of=None):
    if as_of is None:
        as_of = timezone.now()
    for attempt in attempts:
        if (
            attempt.status == QuizAttempt.Status.IN_PROGRESS
            and attempt.quiz.due_at is not None
            and attempt.quiz.due_at <= as_of
        ):
            finalize_attempt(attempt)


MAX_SEGMENT_SECONDS = 600


def segment_seconds(started_at, now):
    # Segments are capped so a tab open overnight does not mess up the average.
    if started_at is None:
        return 0
    return max(0, min(int((now - started_at).total_seconds()), MAX_SEGMENT_SECONDS))


def close_open_segment(attempt, *, as_of=None):
    """Add the running segment/visit to each question's total and close it."""
    if as_of is None:
        as_of = timezone.now()

    open_rows = QuizQuestionTiming.objects.filter(
        attempt=attempt,
        opened_at__isnull=False,
    )
    for timing in open_rows:
        timing.seconds += segment_seconds(timing.opened_at, as_of)
        timing.opened_at = None
        timing.save(update_fields=["seconds", "opened_at", "updated_at"])


def open_segment(attempt, question, *, as_of=None):
    """Start or resume a visit, other open visits get closed first."""
    if as_of is None:
        as_of = timezone.now()

    timing, created = QuizQuestionTiming.objects.get_or_create(
        attempt=attempt,
        question=question,
    )
    
    if timing.opened_at is not None:
        return timing

    close_open_segment(attempt, as_of=as_of)

    last_active = (
        QuizQuestionTiming.objects
        .filter(attempt=attempt)
        .exclude(pk=timing.pk)
        .order_by("-updated_at")
        .first()
    )
    is_new_visit = created or (
        last_active is not None and timing.updated_at < last_active.updated_at
    )

    timing.opened_at = as_of
    if timing.first_opened_at is None:
        timing.first_opened_at = as_of
    if is_new_visit:
        timing.visit_count += 1
    timing.save(
        update_fields=["opened_at", "first_opened_at", "visit_count", "updated_at"]
    )
    return timing


def pause_segment(attempt, question, *, as_of=None):
    """Save the running visit and stop the time until the student returns."""
    if as_of is None:
        as_of = timezone.now()

    timing = QuizQuestionTiming.objects.filter(
        attempt=attempt,
        question=question,
    ).first()
    if timing is None or timing.opened_at is None:
        return timing

    timing.seconds += segment_seconds(timing.opened_at, as_of)
    timing.opened_at = None
    timing.save(update_fields=["seconds", "opened_at", "updated_at"])
    return timing


def touch_segment(attempt, question, *, as_of=None):
    if as_of is None:
        as_of = timezone.now()

    timing = QuizQuestionTiming.objects.filter(
        attempt=attempt,
        question=question,
    ).first()
    if timing is None:
        return None

    # A delayed heartbeat from an old page must not restart its timer.
    last_active = attempt.question_timings.order_by('-updated_at', '-pk').first()
    if last_active.pk != timing.pk:
        return timing

    timing.seconds += segment_seconds(timing.opened_at, as_of)
    timing.opened_at = as_of
    timing.save(update_fields=["seconds", "opened_at", "updated_at"])
    return timing


def calculate_question_time_stats(course, quiz=None, *, attempt_ids=None):
    """Summarize positive recorded time from enrolled students' first submissions."""
    students = Enrollment.objects.filter(course=course).values('student_id')

    if attempt_ids is None:
        attempts = QuizAttempt.objects.filter(
            quiz__course=course, student_id__in=students,
            status=QuizAttempt.Status.SUBMITTED,
        ).exclude(quiz__status=Quiz.Status.DRAFT).order_by('attempt_number', 'pk')
        if quiz is not None:
            attempts = attempts.filter(quiz=quiz)

        attempt_ids = []
        seen = set()
        for attempt in attempts:
            student_quiz = (attempt.student_id, attempt.quiz_id)
            if student_quiz not in seen:
                seen.add(student_quiz)
                attempt_ids.append(attempt.pk)

    timings = QuizQuestionTiming.objects.filter(
        attempt_id__in=attempt_ids,
        attempt__quiz__course=course,
        attempt__student_id__in=students,
        attempt__status=QuizAttempt.Status.SUBMITTED,
        seconds__gt=0,
    ).exclude(attempt__quiz__status=Quiz.Status.DRAFT)
    if quiz is not None:
        timings = timings.filter(attempt__quiz=quiz)

    # Read the sample once so counts, averages and medians use the same records.
    timings = timings.select_related(
        'question__question_template', 'question__template_variation', 'question__quiz',
    ).order_by(
        'question__quiz__title', 'question__position', 'question_id',
    )
    grouped = {}
    for timing in timings:
        question = timing.question
        if question.pk not in grouped:
            grouped[question.pk] = {
                'quiz_id': question.quiz_id,
                'quiz_title': question.quiz.title,
                'question_id': question.pk,
                'question_number': question.position,
                'question_text': question.template_variation.rendered_question,
                'topic': question.question_template.topic,
                'times': [],
            }
        grouped[question.pk]['times'].append(timing.seconds)

    stats = []
    for row in grouped.values():
        values = row.pop('times')
        row.update({
            'attempts': len(values),
            'avg_seconds': round(sum(values) / len(values), 1),
            'median_seconds': round(median(values), 1),
            'max_seconds': max(values),
            'total_seconds': sum(values),
        })
        stats.append(row)
    return stats
