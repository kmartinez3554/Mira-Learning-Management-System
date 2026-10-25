from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.views.decorators.http import require_POST
from courses.models import Course
from question_bank.models import QuestionTemplate
from .models import Quiz, QuizQuestion
from .forms import QuizForm


def is_teacher_of(request, course):
    return request.user.role == "teacher" and course.teacher_id == request.user.id


def visible_quizzes(course, is_course_teacher):
    quizzes = course.quizzes.all()
    if not is_course_teacher:
        quizzes = quizzes.exclude(status=Quiz.Status.DRAFT)
    return quizzes


@login_required
def view_all_quizzes(request, course_id, form=None):
    course = get_object_or_404(Course, pk=course_id)
    is_course_teacher = is_teacher_of(request, course)
    is_enrolled_student = (
        request.user.role == "student"
        and course.enrollments.filter(student=request.user).exists()
    )

    if not (is_course_teacher or is_enrolled_student):
        return redirect("course_list")

    quizzes = list(visible_quizzes(course, is_course_teacher))

    try:
        created_id = int(request.GET.get("created", ""))
    except ValueError:
        created_id = None

    context = {
        "course": course,
        "quizzes": quizzes,
        "is_course_teacher": is_course_teacher,
        "form": (form or QuizForm()) if is_course_teacher else None,
        "show_form": form is not None,
        "created_id": created_id,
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
    quiz.is_published = (quiz.status == Quiz.Status.PUBLISHED)
    quiz.save()
    return redirect(f"{reverse('quizzes:viewAllQuizzes', args=[course.id])}?created={quiz.id}")


@login_required
def quiz_detail(request, course_id, quiz_id):
    course = get_object_or_404(Course, pk=course_id)
    is_course_teacher = is_teacher_of(request, course)
    is_enrolled_student = (
        request.user.role == "student"
        and course.enrollments.filter(student=request.user).exists()
    )

    if not (is_course_teacher or is_enrolled_student):
        return redirect("course_list")

    quiz = get_object_or_404(visible_quizzes(course, is_course_teacher), pk=quiz_id)

    context = {
        "course": course,
        "quiz": quiz,
        "is_course_teacher": is_course_teacher,
        "question_types": QuestionTemplate.ProblemType.choices,
    }
    return render(request, "quiz_detail.html", context)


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

    if request.method == "POST":
        template_id = request.POST.get("question_template_id", "")
        if template_id.isdigit():
            template = get_object_or_404(QuestionTemplate, pk=template_id)
            variation = template.variations.first()
            if not variation:
                messages.error(request, "This question template has no variations available.")
            else:
                next_pos = quiz.questions.count() + 1
                QuizQuestion.objects.create(
                    quiz=quiz,
                    question_template=template,
                    template_variation=variation,
                    position=next_pos,
                )
                messages.success(request, f'Added "{template.topic}" to the quiz.')
                return redirect("quizzes:quiz_detail", course_id=course.id, quiz_id=quiz.id)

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
