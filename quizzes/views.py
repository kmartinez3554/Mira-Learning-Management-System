import logging
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

from autograder.manual_review import grade_with_manual_review
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import ProtectedError
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from courses.documents import format_answer
from courses.models import Course
from question_bank.models import QuestionTemplate
from .models import Quiz, QuizAttempt, QuizQuestion
from .forms import QuizForm
from .services import (
    close_open_segment,
    open_segment,
    pause_segment,
    touch_segment,
)
from notifications import events as notify_events
logger = logging.getLogger(__name__)



def is_teacher_of(request, course):
    return request.user.role == "teacher" and course.teacher_id == request.user.id


def visible_quizzes(course, is_course_teacher):
    quizzes = course.quizzes.all()
    if not is_course_teacher:
        quizzes = quizzes.exclude(status=Quiz.Status.DRAFT)
    return quizzes


def is_enrolled_student(request, course):
    return (
        request.user.role == "student"
        and course.enrollments.filter(student=request.user).exists()
    )


def quiz_questions(quiz):
    return (
        quiz.questions
        .select_related("question_template", "template_variation")
        .order_by("position", "id")
    )


def first_unanswered_question(attempt, quiz):
    answers = attempt.answers or {}
    questions = list(quiz_questions(quiz))
    for question in questions:
        if not str(answers.get(str(question.pk), "")).strip():
            return question
    return questions[0] if questions else None


def answer_matches(correct_answer, answer):
    """Compare student's answer with the template's answer."""
    answer = (answer or "").strip()
    if not answer:
        return False

    correct_answer = correct_answer or {}
    if "value" in correct_answer:
        try:
            return Decimal(answer) == Decimal(str(correct_answer["value"]))
        except InvalidOperation:
            pass

    expected = str(correct_answer.get("ans", "")).strip()
    return bool(expected) and answer.casefold() == expected.casefold()


def save_attempt_answers(attempt, data): 
    answers = attempt.answers or {}
    for question in attempt.quiz.questions.all():
        key = f"q_{question.pk}"
        if key in data:
            answers[str(question.pk)] = data.get(key, "").strip()[:2000]
    attempt.answers = answers
    attempt.save(update_fields=["answers"])


def finalize_attempt(attempt):
    """
    Submit a quiz and grade it using auto-grader.
    Written questions remain pending until teacher review.
    """

    # Step 1: Do not submit an attempt that was already submitted.
    if attempt.status == QuizAttempt.Status.SUBMITTED:
        return

    close_open_segment(attempt)

    # Step 2: Get the student's saved answers.
    student_answers = attempt.answers or {}

    # Step 3: Get any existing teacher-awarded grades.
    manual_grades = attempt.manual_grades or {}

    try:
        # Step 4: Use our auto-grader and manual-review system.
        result = grade_with_manual_review(
            attempt.quiz,
            student_answers,
            manual_grades,
        )

        # Step 5: Store the results.
        attempt.score = result["score"]
        attempt.points_possible = result["points_possible"]
        attempt.grading_status = result["grading_status"]

        # Step 6: Record the grading time only if finalized.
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

        attempt.score = None
        attempt.grading_status = QuizAttempt.GradingStatus.ERROR
        attempt.graded_at = None

    # Step 7: Mark the attempt as submitted.
    attempt.status = QuizAttempt.Status.SUBMITTED
    attempt.submitted_at = attempt.submitted_at or timezone.now()

    # Step 8: Save the updated information to the database.
    attempt.save(update_fields=[
        "score",
        "points_possible",
        "grading_status",
        "graded_at",
        "status",
        "submitted_at",
    ])

    if attempt.grading_status == QuizAttempt.GradingStatus.FINALIZED:
        notify_events.check_failing(attempt.quiz.course, attempt.student)


def auto_submit_expired(attempts):
    for attempt in attempts:
        if attempt.status == QuizAttempt.Status.IN_PROGRESS and attempt.quiz.is_past_due:
            finalize_attempt(attempt)


def attempt_result(attempt):
    """Build the quiuz review after an attempt is submitted."""
    answers = attempt.answers or {}
    rows = []

    # Store each questions grading result by ID
    grading_rows = {}

    is_error = (
        attempt.grading_status == QuizAttempt.GradingStatus.ERROR
    )

    # Use shared grading system for question details
    if not is_error:
        try:
            grading = grade_with_manual_review(
                attempt.quiz,
                answers,
                attempt.manual_grades or {},
            )

            grading_rows = {
                row["question_id"]: row
                for row in grading["question_results"]
            }

        except ValueError:
            is_error = True

    # The saved database status determines what the student seees
    is_pending = (
        attempt.grading_status == QuizAttempt.GradingStatus.PENDING
        and not is_error
    )

    is_finalized = (
        attempt.grading_status == QuizAttempt.GradingStatus.FINALIZED
        and not is_error
    )

    for question in quiz_questions(attempt.quiz):
        answer = str(answers.get(str(question.pk), "")).strip()

        question_grade = grading_rows.get(question.pk, {})
        needs_review = question_grade.get("needs_review", False)
        manual_reviewed = question_grade.get(
            "manual_reviewed", False
        )
        
        is_correct = question_grade.get("is_correct")
        points = question_grade.get("points_awarded")

        # Only reveal an objective answer key after final grading.
        correct_answer = ""

        if (
            is_finalized
            and not manual_reviewed
            and is_correct is False
        ):
            correct_answer = format_answer(
                question.template_variation.correct_answer or {}
            )

        rows.append({
            "question": question,
            "answer": answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "points": points,
            "needs_review": needs_review,
            "manual_reviewed": manual_reviewed,
        })

    percent = None
    if (
        is_finalized
        and attempt.score is not None
        and attempt.points_possible
    ):
        percent = round(
            float(attempt.score) / float(attempt.points_possible) * 100,
            2,
        )

    return {
        "attempt": attempt,
        "rows": rows,
        "percent": percent,
        "is_pending": is_pending,
        "is_finalized": is_finalized,
        "is_error": is_error,
    }

@login_required
def view_all_quizzes(request, course_id, form=None):
    course = get_object_or_404(Course, pk=course_id)
    is_course_teacher = is_teacher_of(request, course)
    is_enrolled_student = (
        request.user.role == "student"
        and course.enrollments.filter(student=request.user).exists()
    )

    is_course_grader = (
        request.user.role == "grader" and course.graders.filter(grader = request.user).exists()
    )

    if not (is_course_teacher or is_enrolled_student or is_course_grader):
        return redirect("course_list")

    quizzes = list(visible_quizzes(course, is_course_teacher))

    if is_enrolled_student:
        attempts = list(
            QuizAttempt.objects.filter(student=request.user, quiz__in=quizzes)
            .select_related("quiz")
            .order_by("attempt_number")
        )
        auto_submit_expired(attempts)
        for quiz in quizzes:
            quiz_attempts = [a for a in attempts if a.quiz_id == quiz.id]
            submitted = [
                a for a in quiz_attempts
                if a.status == QuizAttempt.Status.SUBMITTED
            ]
            quiz.in_progress_attempt = next(
                (a for a in reversed(quiz_attempts)
                 if a.status == QuizAttempt.Status.IN_PROGRESS),
                None,
            )
            quiz.latest_attempt = submitted[-1] if submitted else None
            quiz.attempts_remaining = (
                None if quiz.attempts_allowed is None
                else max(quiz.attempts_allowed - len(submitted), 0)
            )

    try:
        created_id = int(request.GET.get("created", ""))
    except ValueError:
        created_id = None

    context = {
        "course": course,
        "quizzes": quizzes,
        "is_course_teacher": is_course_teacher,
        "is_course_grader": is_course_grader,
        "form": (form or QuizForm()) if is_course_teacher else None,
        "show_form": form is not None,
        "created_id": created_id,
        "deleted": request.GET.get("deleted") == "1",
    }

    return render(request, "viewAllQuizzes.html", context)


@login_required
@require_POST
def quiz_create(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    form = QuizForm(request.POST)
    if not form.is_valid():
        return view_all_quizzes(request, course_id, form=form)

    quiz = form.save(commit=False)
    quiz.course = course
    quiz.save()
    if quiz.status == Quiz.Status.PUBLISHED:
        notify_events.quiz_published(quiz)
    return redirect(f"{reverse('quizzes:viewAllQuizzes', args=[course.id])}?created={quiz.id}")


@login_required
def quiz_detail(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)
    is_course_teacher = is_teacher_of(request, course)
    is_enrolled_student = (
        request.user.role == "student"
        and course.enrollments.filter(student=request.user).exists()
    )

    is_course_grader = (
        request.user.role == "grader" and course.graders.filter(grader=request.user).exists()
    )

    if not (is_course_teacher or is_enrolled_student or is_course_grader):
        return redirect("course_list")

    quiz = get_object_or_404(visible_quizzes(course, is_course_teacher), pk=quiz_id)

    completion = []
    if is_course_teacher:
        auto_submit_expired(
            quiz.attempts
            .filter(status=QuizAttempt.Status.IN_PROGRESS)
            .select_related("quiz")
        )
        attempts_by_student = {}
        for attempt in quiz.attempts.all():
            attempts_by_student.setdefault(attempt.student_id, []).append(attempt)

        for enrollment in course.enrollments.select_related("student"):
            student_attempts = attempts_by_student.get(enrollment.student_id, [])
            submitted = [
                attempt for attempt in student_attempts
                if attempt.status == QuizAttempt.Status.SUBMITTED
            ]
            completion.append({
                "student": enrollment.student,
                "completed": bool(submitted),
                "in_progress": any(
                    attempt.status == QuizAttempt.Status.IN_PROGRESS
                    for attempt in student_attempts
                ),
                "best_attempt": (
                    max(submitted, key=lambda attempt: attempt.score or 0)
                    if submitted else None
                ),
            })

    context = {
        "course": course,
        "quiz": quiz,
        "is_course_teacher": is_course_teacher,
        "question_types": QuestionTemplate.ProblemType.choices,
        "completion": completion,
        "completed_count": sum(1 for row in completion if row["completed"]),
        "updated": request.GET.get("updated") == "1",
        "published": request.GET.get("published") == "1",
        "unpublished": request.GET.get("unpublished") == "1",
        "question_removed": request.GET.get("questionremoved") == "1",
        "delete_blocked": request.GET.get("deleteblocked") == "1",
    }
    return render(request, "quiz_detail.html", context)


@login_required
def quiz_edit(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(course.quizzes, pk=quiz_id)
    was_published = quiz.status == Quiz.Status.PUBLISHED

    if request.method == "POST":
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            if not was_published and quiz.status == Quiz.Status.PUBLISHED:
                notify_events.quiz_published(quiz)
            return redirect(
                f"{reverse('quizzes:quiz_detail', args=[course.id, quiz.id])}?updated=1"
            )
    else:
        form = QuizForm(instance=quiz)

    context = {
        "course": course,
        "quiz": quiz,
        "form": form,
    }
    return render(request, "quiz_edit.html", context)


@login_required
@require_POST
def quiz_publish(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(
        course.quizzes,
        pk=quiz_id,
        status=Quiz.Status.DRAFT,
    )
    quiz.status = Quiz.Status.PUBLISHED
    quiz.save(update_fields=["status"])
    notify_events.quiz_published(quiz)
    return redirect(
        f"{reverse('quizzes:quiz_detail', args=[course.id, quiz.id])}?published=1"
    )


@login_required
@require_POST
def quiz_unpublish(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(
        course.quizzes,
        pk=quiz_id,
        status=Quiz.Status.PUBLISHED,
    )
    quiz.status = Quiz.Status.DRAFT
    quiz.save(update_fields=["status"])
    return redirect(
        f"{reverse('quizzes:quiz_detail', args=[course.id, quiz.id])}?unpublished=1"
    )


@login_required
@require_POST
def quiz_delete(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(course.quizzes, pk=quiz_id)
    detail_url = reverse("quizzes:quiz_detail", args=[course.id, quiz.id])

    try:
        quiz.delete()
    except ProtectedError:
        return redirect(f"{detail_url}?deleteblocked=1")

    return redirect(
        f"{reverse('quizzes:viewAllQuizzes', args=[course.id])}?deleted=1"
    )


@login_required
@require_POST
def quiz_question_delete(request, course_id, quiz_id, question_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(course.quizzes, pk=quiz_id)
    question = get_object_or_404(QuizQuestion, pk=question_id, quiz=quiz)
    question.delete()
    return redirect(
        f"{reverse('quizzes:quiz_detail', args=[course.id, quiz.id])}?questionremoved=1"
    )


@login_required
def quiz_take(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)

    if is_teacher_of(request, course):
        return redirect("quizzes:quiz_detail", course_id=course.id, quiz_id=quiz_id)

    if not is_enrolled_student(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(visible_quizzes(course, False), pk=quiz_id)
    attempt = (
        quiz.attempts
        .filter(student=request.user, status=QuizAttempt.Status.IN_PROGRESS)
        .order_by("-attempt_number")
        .first()
    )

    if attempt and quiz.is_past_due:
        finalize_attempt(attempt)
        messages.info(request, "Time is up. Your saved answers were submitted automatically.")
        attempt = None

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "start":
            if attempt:
                pass
            elif quiz.status != Quiz.Status.PUBLISHED or quiz.is_past_due:
                messages.error(request, "This quiz is not open for new attempts.")
            elif (
                quiz.attempts_allowed is not None
                and quiz.attempts.filter(student=request.user).count() >= quiz.attempts_allowed
            ):
                messages.error(request, "You have used all of your attempts.")
            elif not quiz.questions.exists():
                messages.error(request, "This quiz does not have any questions yet.")
            else:
                last_number = (
                    quiz.attempts.filter(student=request.user)
                    .order_by("-attempt_number")
                    .values_list("attempt_number", flat=True)
                    .first()
                    or 0
                )
                QuizAttempt.objects.create(
                    quiz=quiz,
                    student=request.user,
                    attempt_number=last_number + 1,
                    points_possible=sum(
                        quiz.questions.values_list("points_possible", flat=True)
                    ),
                    expires_at=quiz.due_at,
                )
            return redirect("quizzes:quiz_take", course_id=course.id, quiz_id=quiz.id)

        if action == "submit" and attempt:
            save_attempt_answers(attempt, request.POST)
            finalize_attempt(attempt)
            return redirect(
                f"{reverse('quizzes:quiz_take', args=[course.id, quiz.id])}?submitted=1"
            )

    if attempt and request.method == "GET":
        question = first_unanswered_question(attempt, quiz)
        if question:
            return redirect(
                "quizzes:quiz_question",
                course_id=course.id,
                quiz_id=quiz.id,
                question_id=question.id,
            )

    attempts = list(
        quiz.attempts.filter(student=request.user).order_by("attempt_number")
    )
    submitted = [a for a in attempts if a.status == QuizAttempt.Status.SUBMITTED]
    latest = submitted[-1] if submitted else None

    if attempt:
        answers = attempt.answers or {}
        question_rows = [
            {
                "question": question,
                "answer": answers.get(str(question.pk), ""),
                "problem_type": question.question_template.problem_type,
            }
            for question in quiz_questions(quiz)
        ]
    else:
        question_rows = []

    attempts_remaining = (
        None if quiz.attempts_allowed is None
        else max(quiz.attempts_allowed - len(submitted), 0)
    )
    can_start = (
        attempt is None
        and quiz.status == Quiz.Status.PUBLISHED
        and not quiz.is_past_due
        and quiz.questions.exists()
        and (quiz.attempts_allowed is None or len(attempts) < quiz.attempts_allowed)
    )

    context = {
        "course": course,
        "quiz": quiz,
        "attempt": attempt,
        "question_rows": question_rows,
        "choice_letters": ["A", "B", "C", "D", "E", "F"],
        "question_count": quiz.questions.count(),
        "attempts_remaining": attempts_remaining,
        "attempts_allowed": quiz.attempts_allowed,
        "can_start": can_start,
        "next_attempt_number": attempts[-1].attempt_number + 1 if attempts else 1,
        # Keep the last review hidden while a retake is in progress.
        "result": attempt_result(latest) if latest and not attempt else None,
        "attempt_history": submitted,
        "submitted": request.GET.get("submitted") == "1",
    }
    return render(request, "quiz_take.html", context)


@login_required
@require_POST
def quiz_attempt_save(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_enrolled_student(request, course):
        return JsonResponse({"error": "You are not enrolled in this course."}, status=403)

    quiz = get_object_or_404(course.quizzes, pk=quiz_id)
    attempt = (
        quiz.attempts
        .filter(student=request.user, status=QuizAttempt.Status.IN_PROGRESS)
        .order_by("-attempt_number")
        .first()
    )
    if not attempt:
        return JsonResponse({"error": "No attempt is in progress."}, status=400)

    if quiz.is_past_due:
        finalize_attempt(attempt)
        return JsonResponse({"submitted": True})

    question_id = request.POST.get("question_id", "")
    if question_id.isdigit():
        question = quiz.questions.filter(pk=question_id).first()
        if question:
            if request.POST.get("action") == "pause":
                pause_segment(attempt, question)
            else:
                touch_segment(attempt, question)

    save_attempt_answers(attempt, request.POST)
    return JsonResponse({"saved": True})


@login_required
def quiz_question(request, course_id, quiz_id, question_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_enrolled_student(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(visible_quizzes(course, False), pk=quiz_id)
    attempt = (
        quiz.attempts
        .filter(student=request.user, status=QuizAttempt.Status.IN_PROGRESS)
        .order_by("-attempt_number")
        .first()
    )

    if not attempt:
        return redirect("quizzes:quiz_take", course_id=course.id, quiz_id=quiz.id)

    if quiz.is_past_due:
        finalize_attempt(attempt)
        messages.info(request, "Time is up. Your saved answers were submitted automatically.")
        return redirect("quizzes:quiz_take", course_id=course.id, quiz_id=quiz.id)

    question = get_object_or_404(QuizQuestion, pk=question_id, quiz=quiz)
    question_list = list(quiz_questions(quiz))
    index = question_list.index(question)

    if request.method == "POST":
        action = request.POST.get("action", "save")
        save_attempt_answers(attempt, request.POST)

        if action == "submit":
            finalize_attempt(attempt)
            return redirect(
                f"{reverse('quizzes:quiz_take', args=[course.id, quiz.id])}?submitted=1"
            )

        target = question
        if action == "next" and index + 1 < len(question_list):
            target = question_list[index + 1]
        elif action == "prev" and index > 0:
            target = question_list[index - 1]

        return redirect(
            "quizzes:quiz_question",
            course_id=course.id,
            quiz_id=quiz.id,
            question_id=target.id,
        )

    open_segment(attempt, question)

    answers = attempt.answers or {}
    question_links = [
        {
            "question": item,
            "number": number,
            "answered": bool(str(answers.get(str(item.pk), "")).strip()),
        }
        for number, item in enumerate(question_list, start=1)
    ]

    context = {
        "course": course,
        "quiz": quiz,
        "attempt": attempt,
        "question": question,
        "number": index + 1,
        "question_count": len(question_list),
        "answered_count": sum(1 for item in question_links if item["answered"]),
        "question_links": question_links,
        "answer": answers.get(str(question.pk), ""),
        "problem_type": question.question_template.problem_type,
        "choice_letters": ["A", "B", "C", "D", "E", "F"],
        "prev_id": question_list[index - 1].id if index > 0 else None,
        "next_id": question_list[index + 1].id if index + 1 < len(question_list) else None,
    }
    return render(request, "quiz_question.html", context)


@login_required
def quiz_add_existing(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    quiz = get_object_or_404(
        course.quizzes,
        pk=quiz_id,
        status=Quiz.Status.DRAFT,
    )

    selected_type = request.GET.get("type", "")
    type_dict = dict(QuestionTemplate.ProblemType.choices)
    type_label = type_dict.get(selected_type, selected_type)

    add_url = reverse("quizzes:quiz_add_existing", args=[course.id, quiz.id])
    if selected_type:
        add_url = f"{add_url}?{urlencode({'type': selected_type})}"

    if request.method == "POST":
        template_id = request.POST.get("question_template_id", "")
        if template_id.isdigit():
            template = get_object_or_404(QuestionTemplate, pk=template_id)
            variation = template.variations.first()
            if not variation:
                messages.error(request, "This question template has no variations available.")
            elif quiz.questions.filter(question_template=template).exists():
                messages.error(request, f'"{template.topic}" is already in this quiz.')
            else:
                next_pos = quiz.questions.count() + 1
                QuizQuestion.objects.create(
                    quiz=quiz,
                    question_template=template,
                    template_variation=variation,
                    position=next_pos,
                )
                messages.success(request, f'Added "{template.topic}" to the quiz.')
            return redirect(add_url)

    templates = QuestionTemplate.objects.filter(
        problem_type=selected_type
    ).prefetch_related("variations").order_by("subject", "topic", "id")

    context = {
        "course": course,
        "quiz": quiz,
        "selected_type": selected_type,
        "type_label": type_label,
        "templates": templates,
    }
    return render(request, "quiz_add_existing.html", context)
