from django.db.models import Avg, Count, Max, Q, Sum
from django.utils import timezone

from courses.models import Enrollment
from .models import Quiz, QuizAttempt, QuizQuestionTiming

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

    timing, _ = QuizQuestionTiming.objects.get_or_create(
        attempt=attempt,
        question=question,
    )
    timing.seconds += segment_seconds(timing.opened_at, as_of)
    timing.opened_at = as_of
    timing.save(update_fields=["seconds", "opened_at", "updated_at"])
    return timing


def calculate_question_time_stats(course, quiz=None):
    """Seconds per question across the submitted attempts (for the statistics page)."""
    timings = QuizQuestionTiming.objects.filter(
        attempt__quiz__course=course,
        attempt__status=QuizAttempt.Status.SUBMITTED,
        seconds__gt=0,
    )
    if quiz is not None:
        timings = timings.filter(attempt__quiz=quiz)

    seconds_by_question = {}
    for question_id, seconds in timings.values_list("question_id", "seconds"):
        seconds_by_question.setdefault(question_id, []).append(seconds)

    grouped = (
        timings.values(
            "question_id",
            "question__position",
            "question__question_template__topic",
            "question__quiz_id",
            "question__quiz__title",
        )
        .annotate(
            attempts=Count("id"),
            avg_seconds=Avg("seconds"),
            total_seconds=Sum("seconds"),
            max_seconds=Max("seconds"),
        )
        .order_by("question__quiz__title", "question__position", "question_id")
    )

    stats = []
    for row in grouped:
        values = sorted(seconds_by_question.get(row["question_id"], []))
        middle = len(values) // 2
        if len(values) % 2:
            median = values[middle]
        else:
            median = (values[middle - 1] + values[middle]) / 2
        stats.append({
            "quiz_id": row["question__quiz_id"],
            "quiz_title": row["question__quiz__title"],
            "question_id": row["question_id"],
            "question_number": row["question__position"],
            "topic": row["question__question_template__topic"],
            "attempts": row["attempts"],
            "avg_seconds": round(row["avg_seconds"], 1),
            "median_seconds": round(median, 1),
            "max_seconds": row["max_seconds"],
            "total_seconds": row["total_seconds"],
        })
    return stats
