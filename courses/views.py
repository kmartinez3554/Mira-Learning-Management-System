import os
import calendar
from difflib import SequenceMatcher

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Count, ProtectedError, Q
from django.http import FileResponse, Http404, JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from django.utils import timezone

from assessments.models import Assignment, Submission
from assessments.services import (
    TARGET_GRADE, calculate_course_grade, calculate_class_grade_stats,
    calculate_class_average,
    calculate_course_grade_distribution,
)
from assessments.forms import AssignmentForm
from quizzes.services import calculate_course_quiz_statistics
from question_bank.models import AssignmentQuestion
from .forms import CourseForm
from .documents import generate_assignment_files
from .charts import render_grade_distribution
from .services import (
    count_enrolled_students, count_incomplete_assignments,
    students_with_incomplete_assignments,
    incomplete_assignment_details,
    assignments_awaiting_grading,
)
from .models import Course, Enrollment, CourseGrader
from .forms_grading import GraderScoreForm
from notifications import events as notify_events

from decimal import Decimal, InvalidOperation

from django.http import HttpResponseBadRequest
from quizzes.models import Quiz, QuizAttempt
from collections import defaultdict
from datetime import date, timedelta

COMMENT_MAX_LENGTH = 1000

@login_required
def course_list(request):
    if request.user.role == 'teacher':
        courses = Course.objects.filter(
            teacher = request.user
        )
    elif request.user.role == 'student':
        courses = Course.objects.filter(
            enrollments__student = request.user
        )
    elif request.user.role == 'grader':
        courses = Course.objects.filter(
            graders__grader = request.user
        )
    else:
        courses = Course.objects.none()
    
    search_query = request.GET.get('search', '').strip()

    if search_query:
        courses = courses.filter(
            Q(name__icontains = search_query) | Q(section__icontains = search_query)
        )
    
    status_filter = request.GET.get('status', 'all')

    if status_filter not in ('all', 'active', 'inactive'):
       status_filter = 'all'

    if status_filter == 'active':
        courses = courses.filter(is_active = True)
    elif status_filter == 'inactive':
        courses = courses.filter(is_active = False)

    active_courses = courses.filter(is_active = True)
    inactive_courses = courses.filter(is_active = False)

    return render(
        request, 'courses/course_list.html', {
            'active_courses': active_courses,
            'inactive_courses': inactive_courses,
            'search_query': search_query,
            'status_filter': status_filter,
            }
    )

@login_required
def calendar_view(request):
    if request.user.role != 'student':
        return redirect('course_list')

    today = timezone.localdate()

    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))

        if not (1 <= year <= 9999 and 1 <= month <= 12):
            raise ValueError

    except (TypeError, ValueError):
        year = today.year
        month = today.month

    first_day = date(year, month, 1)

    previous_month = first_day - timedelta(days=1)

    if month == 12:
        next_month = date(year + 1, 1, 1) if year < 9999 else first_day
    else:
        next_month = date(year, month + 1, 1)

    enrolled_courses = list(
        Course.objects.filter(
            enrollments__student = request.user).order_by("id")
    )

    selected_course = request.GET.get("course", "all")
    selected_type = request.GET.get("type", "all")

    if selected_type not in ("all", "assignment", "quiz"):
        selected_type = "all"

    valid_course_ids = {
        str(course.id) for course in enrolled_courses
    }

    if selected_course != "all" and selected_course not in valid_course_ids:
        selected_course = "all"

    if selected_course == "all":
        filtered_courses = enrolled_courses
    else:
        filtered_courses = [
            course for course in enrolled_courses
            if str(course.id) == selected_course
        ]

    course_color_map = {
        course.id: course.color
        for course in enrolled_courses
    }

    course_legend = [
        {
            "name": str(course),
            "color": course_color_map[course.id],
        }
        for course in enrolled_courses
    ]

    assignments = Assignment.objects.none()
    quizzes = Quiz.objects.none()

    if selected_type in ("all", "assignment"):
        assignments = Assignment.objects.filter(
            course__in=filtered_courses,
            due_at__date__year=year,
            due_at__date__month=month,
        ).exclude(
            status=Assignment.Status.DRAFT
        ).select_related("course")

    if selected_type in ("all", "quiz"):
        quizzes = Quiz.objects.filter(
            course__in=filtered_courses,
            due_at__date__year=year,
            due_at__date__month=month,
        ).exclude(
            status=Quiz.Status.DRAFT
        ).select_related("course")

    events_by_date = defaultdict(list)

    for assignment in assignments:
        due_date = timezone.localtime(assignment.due_at).date()

        events_by_date[due_date].append({
            "type": "Assignment",
            "title": assignment.title,
            "course": str(assignment.course),
            "color": course_color_map[assignment.course_id],
            "time": timezone.localtime(
                assignment.due_at
            ).strftime("%I:%M %p"),
            "url": (
                reverse(
                    "assignment_list",
                    args=[assignment.course_id]
                )
                + f"#assignment-{assignment.id}"
            ),
        })

    for quiz in quizzes:
        due_date = timezone.localtime(quiz.due_at).date()

        events_by_date[due_date].append({
            "type": "Quiz",
            "title": quiz.title,
            "course": str(quiz.course),
            "color": course_color_map[quiz.course_id],
            "time": timezone.localtime(
                quiz.due_at
            ).strftime("%I:%M %p"),
            "url": reverse(
                "quizzes:quiz_take",
                args=[quiz.course_id, quiz.id]
            ),
        })

    month_calendar = calendar.Calendar(firstweekday=6)

    weeks = []

    for week in month_calendar.monthdatescalendar(year, month):
        days = []

        for day in week:
            events = sorted(
                events_by_date.get(day, []),
                key=lambda event: event["time"]
            )

            days.append({
                "date": day,
                "day_number": day.day,
                "in_month": day.month == month,
                "is_today": day == today,
                "events": events,
                "visible_events": events[:2],
                "extra_count": max(len(events) - 2, 0),
                "selected_course": selected_course,
                "selected_type": selected_type,
            })

        weeks.append(days)

    return render(
        request,
        'courses/calendar.html',
        {
            "weeks": weeks,
            "month_title": first_day.strftime("%B %Y"),
            "previous_month": previous_month,
            "next_month": next_month,
            "course_legend": course_legend,
            "enrolled_courses": enrolled_courses,
            "selected_course": selected_course,
            "selected_type": selected_type,
            "year": year,
            "month": month,
        }
    )


@login_required
def calendar_day_view(request, year, month, day):
    if request.user.role != "student":
        return redirect("course_list")
    try:
        selected_date = date(year, month, day)
    except ValueError:
        raise Http404("Invalid calendar date")

    enrolled_courses = list(
        Course.objects.filter(
            enrollments__student=request.user
        ).order_by("id")
    )

    course_color_map = {
        course.id: course.color
        for course in enrolled_courses
    }

    assignments = Assignment.objects.filter(
        course__in=enrolled_courses,
        due_at__date=selected_date,
    ).exclude(
        status=Assignment.Status.DRAFT
    ).select_related("course")

    quizzes = Quiz.objects.filter(
        course__in=enrolled_courses,
        due_at__date=selected_date,
    ).exclude(
        status=Quiz.Status.DRAFT
    ).select_related("course")

    events = []

    for assignment in assignments:
        local_due = timezone.localtime(
            assignment.due_at
        )
        events.append({
            "type": "Assignment",
            "title": assignment.title,
            "course": str(assignment.course),
            "color": course_color_map[assignment.course_id],
            "time": local_due.strftime("%I:%M %p"),
            "due_at": local_due,
            "url": (
                reverse(
                    "assignment_list",
                    args=[assignment.course_id]
                )
                + f"#assignment-{assignment.id}"
            ),
        })

    for quiz in quizzes:
        local_due = timezone.localtime(
            quiz.due_at
        )
        events.append({
            "type": "Quiz",
            "title": quiz.title,
            "course": str(quiz.course),
            "color": course_color_map[quiz.course_id],
            "time": local_due.strftime("%I:%M %p"),
            "due_at": local_due,
            "url": reverse(
                "quizzes:quiz_take",
                args=[quiz.course_id, quiz.id]
            ),
        })

    events.sort(key=lambda event: event["due_at"])

    calendar_url = (
        reverse("calendar")
        + f"?year={year}&month={month}"
    )

    return render(
        request,
        "courses/calendar_day.html",
        {
            "selected_date": selected_date,
            "events": events,
            "calendar_url": calendar_url,
        }
    )


@login_required
def course_detail(request, course_id):

    overall_grade = None
    earned_points = 0
    possible_points = 0
    class_average = None
    graded_student_count = 0
    class_graded_student_count = 0
    incomplete_assignment_count = 0
    incomplete_students = []
    missing_assignments = []
    below_target_students = []

    if request.user.role == 'teacher':
        courses = Course.objects.filter(
            teacher=request.user
        )

    elif request.user.role == 'student':
        courses = Course.objects.filter(
            enrollments__student=request.user
        )

    elif request.user.role == 'grader':
        courses = Course.objects.filter(
            graders__grader=request.user
        )

    else:
        courses = Course.objects.none()

    course = get_object_or_404(
        courses,
        pk=course_id
    )

    awaiting_grading = Submission.objects.none()
    pending_assignments = Assignment.objects.none()
    overdue_assignments = Assignment.objects.none()

    if request.user.role == 'teacher':
        awaiting_grading = assignments_awaiting_grading(course)

        incomplete_assignment_count = count_incomplete_assignments(course)
        incomplete_students = students_with_incomplete_assignments(course)
        missing_assignments = incomplete_assignment_details(course)
        average_data = calculate_class_grade_stats(course, include_students=True)
        class_average_data = calculate_class_average(course)
        class_average = class_average_data['class_average']
        class_graded_student_count = class_average_data['graded_student_count']
        graded_student_count = average_data['graded_student_count']
        below_target_students = average_data['below_target_students']

    if request.user.role == 'student':
        now = timezone.now()

        unsubmitted_assignments = Assignment.objects.filter(
            course = course,
            status = Assignment.Status.PUBLISHED
        ).exclude(
            submissions__student = request.user
        )

        overdue_assignments = unsubmitted_assignments.filter(
            due_at__lt = now
        ).order_by('due_at', 'title')

        pending_assignments = unsubmitted_assignments.filter(
            Q(due_at__gte = now) | Q(due_at__isnull = True)
        ).order_by('due_at', 'title')

        grade_data = calculate_course_grade(
            course,
            request.user
        )

        overall_grade = grade_data['overall_grade']
        earned_points = grade_data['earned_points']
        possible_points = grade_data['possible_points']

    if request.user.role == "teacher":
        template_name = "courses/course_detail_teacher.html"
    elif request.user.role == "student":
        template_name = 'courses/course_detail_student.html'
    elif request.user.role == "grader":
        template_name = 'courses/course_detail_grader.html'
    else:
        raise Http404("Course not found.")

    return render(
        request,
        template_name,
        {
            'course': course,
            'enrolled_student_count': count_enrolled_students(course),
            'incomplete_assignment_count': incomplete_assignment_count,
            'incomplete_students': incomplete_students,
            'missing_assignments': missing_assignments,
            'target_grade': TARGET_GRADE,
            'below_target_students': below_target_students,
            'pending_assignments': pending_assignments,
            'overdue_assignments': overdue_assignments,
            'awaiting_grading': awaiting_grading,
            'overall_grade': overall_grade,
            'earned_points': earned_points,
            'possible_points': possible_points,
            'class_average': class_average,
            'graded_student_count': graded_student_count,
            'class_graded_student_count': class_graded_student_count,
        }
    )



@login_required
def course_grades(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    is_course_teacher = (
        request.user.role == "teacher"
        and course.teacher_id == request.user.id
    )

    is_enrolled_student = (
        request.user.role == "student"
        and Enrollment.objects.filter(
            course=course,
            student=request.user
        ).exists()
    )

    if not (is_course_teacher or is_enrolled_student):
        return redirect("course_list")

    assignments = list(
        Assignment.objects.filter(course=course)
        .exclude(status=Assignment.Status.DRAFT)
        .order_by("due_at", "title")
    )

    quizzes = list(
        Quiz.objects.filter(course=course)
        .exclude(status=Quiz.Status.DRAFT)
        .order_by("due_at", "title")
    )

    context = {
        "course": course,
        "is_course_teacher": is_course_teacher,
        "assignments": assignments,
        "quizzes": quizzes,
    }

    if is_course_teacher:
        enrollments = Enrollment.objects.filter(
            course=course
        ).select_related("student")

        students = []

        for enrollment in enrollments:
            student = enrollment.student
            grade = calculate_course_grade(course, student)

            student_submissions = {
                submission.assignment_id: submission
                for submission in Submission.objects.filter(
                    assignment__course=course,
                    student=student
                )
            }

            students.append({
                "student": student,
                "grade": grade,
                "submissions": student_submissions,
            })

        average = calculate_class_average(course)

        context.update({
            "students": students,
            "enrollments": enrollments,
            "class_average": average["class_average"],
            "submissions": Submission.objects.filter(
                assignment__course=course
            ).select_related(
                "assignment", "student"
            ).order_by("student__last_name", "assignment__title"),


        })

        search_query = request.GET.get(
            "submission_search", ""
        ).strip().lower()

        status_filter = request.GET.get(
            "submission_status", "all"
        )

        valid_statuses = {
            "all", "pending", "review", "finalized", "excused",
            "needs_attention"
        }

        if status_filter not in valid_statuses:
            status_filter = "all"

        submissions = list(context["submissions"])

        def fuzzy_match(query, value):
            value = value.lower()

            if query in value:
                return True

            words = value.split()

            return any(
                SequenceMatcher(None, query, word).ratio() >= 0.75
                for word in words
            )

        if search_query:
            submissions = [
                submission for submission in submissions
                if fuzzy_match(
                    search_query,
                    " ".join([
                        submission.student.first_name,
                        submission.student.last_name,
                        submission.student.email,
                        submission.assignment.title,
                    ])
                )
                or any(
                    fuzzy_match(search_query, value)
                    for value in [
                        submission.student.first_name,
                        submission.student.last_name,
                        submission.student.email,
                        submission.assignment.title,
                    ]
                )
            ]

        if status_filter == "needs_attention":
            submissions = [
                submission for submission in submissions
                if submission.grading_status in ("pending", "review")
            ]
        elif status_filter != "all":
            submissions = [
                submission for submission in submissions
                if submission.grading_status == status_filter
            ]

        context["submissions"] = submissions
        context["submission_search"] = search_query
        context["submission_status"] = status_filter

    else:
        context.update(
            calculate_course_grade(course, request.user)
        )

        student_submissions = {
            submission.assignment_id: submission
            for submission in Submission.objects.filter(
                assignment__course=course,
                student=request.user
            )
        }

        for assignment in assignments:
            assignment.my_submission = student_submissions.get(
                assignment.id
            )

        for quiz in quizzes:
            attempts = list(
                QuizAttempt.objects.filter(
                    quiz=quiz,
                    student=request.user
                ).order_by("-attempt_number")
            )
            quiz.my_attempt = attempts[0] if attempts else None

            finalized = [
                attempt for attempt in attempts
                if attempt.status == QuizAttempt.Status.SUBMITTED
                and attempt.grading_status
                == QuizAttempt.GradingStatus.FINALIZED
                and attempt.score is not None
                and attempt.points_possible > 0
            ]

            quiz.best_attempt = (
                max(
                    finalized,
                    key=lambda attempt:
                    attempt.score / attempt.points_possible
                )
                if finalized else None
            )

    return render(
        request,
        "courses/course_grades.html",
        context,
    )


@login_required
def course_statistics(request, course_id):
    course = get_object_or_404(Course, pk=course_id, teacher=request.user)

    as_of = timezone.now()
    quizzes = course.quizzes.exclude(status=Quiz.Status.DRAFT).order_by('title', 'pk')
    quiz_filter_options = [
        {
            'id': str(quiz.pk),
            'title': quiz.title,
            'is_open': quiz.status == Quiz.Status.PUBLISHED and (
                quiz.due_at is None or quiz.due_at > as_of
            ),
        }
        for quiz in quizzes
    ]
    selected_quiz = request.GET.get('quiz', '')
    quiz_status = request.GET.get('quiz_status', 'all')
    quiz_search = request.GET.get('quiz_search', '').strip()

    if quiz_status not in ('all', 'open', 'ended'):
        quiz_status = 'all'

    # Use the same word-by-word title matching for the dropdown and quiz results.
    quiz_choices = []
    for quiz in quiz_filter_options:
        if quiz_status == 'open' and not quiz['is_open']:
            continue
        if quiz_status == 'ended' and quiz['is_open']:
            continue
        if all(term in quiz['title'].lower() for term in quiz_search.lower().split()):
            quiz_choices.append(quiz)

    # Accept only this course's visible choices
    if not any(quiz['id'] == selected_quiz for quiz in quiz_choices):
        selected_quiz = ''

    quiz_id = int(selected_quiz) if selected_quiz else None

    quiz_statistics = calculate_course_quiz_statistics(course, as_of=as_of, quiz_id=quiz_id)
    matching_quiz_ids = {quiz['id'] for quiz in quiz_choices}
    quiz_statistics = [stats for stats in quiz_statistics if str(stats['quiz'].pk) in matching_quiz_ids]

    stats = calculate_class_grade_stats(course, include_students=True)
    missing_assignments = incomplete_assignment_details(course)
    distribution = calculate_course_grade_distribution(course)

    # Draw from the distributions already calculated above.
    distribution['chart_data_uri'] = render_grade_distribution(distribution)

    for quiz in quiz_statistics:
        quiz['results']['chart_data_uri'] = render_grade_distribution(quiz['results'])
        for question in quiz['question_time_stats']:
            # Convert seconds to minutes:seconds before passing them to the template.
            for field in ('avg_seconds', 'median_seconds'):
                minutes, seconds = divmod(round(question[field]), 60)
                question[f'{field}_display'] = f'{minutes:02d}:{seconds:02d}'

    return render(request, 'courses/statistics/course_statistics.html', {
        **stats,
        'class_graded_student_count': stats['graded_student_count'],
        'course_grade_distribution': distribution,
        'course': course,
        'target_grade': TARGET_GRADE,
        'enrolled_student_count': count_enrolled_students(course),
        'quiz_choices': quiz_choices,
        'quiz_filter_options': quiz_filter_options,
        'quiz_search': quiz_search,
        'selected_quiz': selected_quiz,
        'quiz_status': quiz_status,
        'incomplete_assignment_count': len(missing_assignments),
        'missing_assignments': missing_assignments,
        'awaiting_grading': assignments_awaiting_grading(course),
        'quiz_statistics': quiz_statistics,
        'quizzes_awaiting_completion': sum(
            len(quiz['incomplete_students']) for quiz in quiz_statistics if quiz['is_open']
        ),
    })


@login_required
def course_create(request):
    if request.user.role != 'teacher':
        return redirect('course_list')

    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)

        if form.is_valid():
            course = form.save(commit = False)
            course.teacher = request.user
            course.save()

            return redirect(
                'course_detail',
                course_id = course.id
            )
    else:
        form = CourseForm()

    return render(
        request,
        'courses/course_form.html',
        {'form': form}
    )

@login_required
def course_edit(request, course_id):
    # Only the teacher who owns the course can edit it.
    if request.user.role != "teacher":
        return redirect("course_list")

    course = get_object_or_404(
        Course,
        pk=course_id,
        teacher=request.user
    )

    if request.method == "POST":
        form = CourseForm(
            request.POST,
            request.FILES,
            instance=course
        )

        if form.is_valid():
            form.save()
            return redirect(
                "course_detail",
                course_id=course.id
            )
    else:
        form = CourseForm(instance=course)

    return render(
        request,
        "courses/course_form.html",
        {
            "form": form,
            "course": course,
            "is_editing": True,
        }
    )




@login_required
def classlist(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    is_course_teacher = (request.user.role == "teacher" and course.teacher_id == request.user.id)
    is_enrolled_student = (request.user.role == "student" 
                           and course.enrollments.filter(student=request.user).exists())

    is_course_grader = (request.user.role == "grader" and course.graders.filter(grader = request.user).exists())

    if not (is_course_teacher or is_enrolled_student or is_course_grader):
        return redirect("course_list")

    enrolled_students = (
        course.enrollments
        .select_related("student")
        .order_by(
            "student__last_name",
            "student__first_name",
            "student__id",
        )
    )

    assigned_graders = (
        CourseGrader.objects.filter(course = course).select_related("grader").order_by("grader__last_name", "grader__first_name", "grader__email")
    )

    available_graders = get_user_model().objects.none()

    if is_course_teacher:
        available_graders = (get_user_model().objects.filter(
            role = "grader",
            is_active = True,
            is_staff = False,
            is_superuser = False,
        ).exclude(
            pk__in = assigned_graders.values_list("grader_id", flat = True)
        ).order_by("last_name", "first_name", "email")
        )

    return render(
        request,
        "courses/classlist/classlist.html",
        {"course": course,
         "enrolled_students": enrolled_students,
         "is_course_teacher": is_course_teacher,
         "is_course_grader": is_course_grader,
         "teacher": course.teacher,
         "assigned_graders": assigned_graders,
         "available_graders": available_graders,
        }
    )

@login_required
@require_POST
def assign_course_grader(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    if (
        request.user.role != "teacher"
        or course.teacher_id != request.user.id
    ):
        return JsonResponse(
            {"error": "Only course teacher can assign graders."},
            status=403,
        )

    grader_id = request.POST.get("grader_id")

    grader = get_object_or_404(
        get_user_model().objects.filter(
            role="grader",
            is_active=True,
            is_staff=False,
            is_superuser=False,
        ),
        pk=grader_id,
    )

    CourseGrader.objects.get_or_create(
        course=course,
        grader=grader,
    )

    return redirect("classlist", course_id=course.id)


@login_required
@require_GET
def manage_roster(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.user.role != 'teacher' or course.teacher_id != request.user.id:
        return redirect('course_list')

    enrolled_students = course.enrollments.select_related('student').order_by(
        'student__last_name', 'student__first_name', 'student__id',
    )
    return render(request, 'courses/classlist/manage_roster.html', {
        'course': course,
        'enrolled_students': enrolled_students,
        'roster_students': [roster_student_data(enrollment.student) for enrollment in enrolled_students],
    })


def roster_student_data(student):
    return {
        'id': student.pk,
        'name': student.get_full_name() or 'Name not provided',
        'first_name': student.first_name,
        'last_name': student.last_name,
        'email': student.email,
    }


@login_required
@require_GET
def roster_student_search(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.user.role != 'teacher' or course.teacher_id != request.user.id:
        return JsonResponse({'error': 'Only the course teacher can search students.'}, status=403)

    students = get_user_model().objects.filter(
        role='student', is_active=True, is_staff=False, is_superuser=False,
    ).exclude(pk__in=course.enrollments.values_list('student_id', flat=True))
    for term in request.GET.get('q', '').strip().split():
        students = students.filter(
            Q(first_name__icontains=term) | Q(last_name__icontains=term) | Q(email__icontains=term)
        )
    students = list(students.order_by('last_name', 'first_name', 'pk')[:21])
    return JsonResponse({
        'students': [roster_student_data(student) for student in students[:20]],
        'has_more': len(students) > 20,
    })


@login_required
@require_POST
def roster_update(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.user.role != 'teacher' or course.teacher_id != request.user.id:
        return JsonResponse({'error': 'Only the course teacher can manage students.'}, status=403)

    action = request.POST.get('action')
    if action == 'add':
        email = request.POST.get('email', '').strip()
        
        try:
            validate_email(email)
        except ValidationError:
            return JsonResponse({'error': 'Enter a valid email address.'}, status=400)
        
        student = get_user_model().objects.filter(email__iexact=email).first()
        
        if student is None:
            return JsonResponse({'error': "Student couldn't be found."}, status=404)
        
        if student.role != 'student' or not student.is_active or student.is_staff or student.is_superuser:
            return JsonResponse({'error': 'This account is not eligible for enrollment.'}, status=400)
        _, created = Enrollment.objects.get_or_create(course=course, student=student)
        message = 'Student added to roster.' if created else 'Student already in the roster.'
    
    elif action == 'remove':
        try:
            student_id = int(request.POST.get('student_id', ''))
            
            if not 0 < student_id <= 9223372036854775807:
                raise ValueError
        
        except ValueError:
            return JsonResponse({'error': 'Invalid student.'}, status=400)
        
        # Delete membership only; coursework remains attached to the student.
        deleted, _ = course.enrollments.filter(student_id=student_id).delete()
        message = 'Student removed from roster.' if deleted else 'Student is no longer in the roster.'
    else:
        return JsonResponse({'error': 'Invalid roster action.'}, status=400)

    enrollments = course.enrollments.select_related('student').order_by(
        'student__last_name', 'student__first_name', 'student__id',
    )
    return JsonResponse({
        'message': message,
        'students': [roster_student_data(enrollment.student) for enrollment in enrollments],
    })


def visible_assignments(course, is_course_teacher):
    assignments = course.assignments.all()
    
    if not is_course_teacher:
        assignments = assignments.exclude(status=Assignment.Status.DRAFT)
    
    return assignments


def int_param(request, name):
    try:
        return int(request.GET.get(name, ""))
    except ValueError:
        return None


def is_teacher_of(request, course):
    return request.user.role == "teacher" and course.teacher_id == request.user.id

def is_grader_of(request, course):
    return(request.user.role == "grader" and CourseGrader.objects.filter(course = course, grader = request.user).exists())


def assignment_page(request, course, is_course_teacher, form=None, is_course_grader=False):
    assignments, filters = filter_assignments(
        request, list(visible_assignments(course, is_course_teacher))
    )

    if is_course_teacher:
        problem_counts = dict(
            AssignmentQuestion.objects.filter(assignment__course=course)
            .order_by()
            .values_list("assignment")
            .annotate(total=Count("id"))
        )
        submission_counts = dict(
            Submission.objects.filter(assignment__course=course)
            .order_by()
            .values_list("assignment")
            .annotate(total=Count("id"))
        )
        for assignment in assignments:
            assignment.problem_count = problem_counts.get(assignment.id, 0)
            assignment.submission_count = submission_counts.get(assignment.id, 0)
    elif not is_course_grader:
        my_submissions = {
            submission.assignment_id: submission
            for submission in Submission.objects.filter(student=request.user, assignment__course=course)
        }
        for assignment in assignments:
            assignment.my_submission = my_submissions.get(assignment.id)

    return render(
        request,
        "courses/assignments/assignment_list.html",
        {
            "course": course,
            "assignments": assignments,
            "is_course_teacher": is_course_teacher,
            "is_course_grader": is_course_grader,
            "form": (form or AssignmentForm()) if is_course_teacher else None,
            "show_form": form is not None,
            "submitted_id": int_param(request, "submitted"),
            "missing_id": int_param(request, "missing"),
            "too_long_id": int_param(request, "toolong"),
            "created_id": int_param(request, "created"),
            "published_id": int_param(request, "published"),
            "updated_id": int_param(request, "updated"),
            "unpublished_id": int_param(request, "unpublished"),
            "deleted": request.GET.get("deleted") == "1",
            "delete_blocked": request.GET.get("deleteblocked") == "1",
            "filters": filters,
            "status_choices": STAFF_STATUS_FILTERS if is_course_teacher else STUDENT_STATUS_FILTERS,
            "enrolled_count": course.enrollments.count(),
            "comment_max_length": COMMENT_MAX_LENGTH,
        }
    )


@login_required
def assignment_list(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    is_course_teacher = is_teacher_of(request, course)
    is_enrolled_student = (request.user.role == "student"
                           and course.enrollments.filter(student=request.user).exists())

    is_course_grader = is_grader_of(request, course)

    if not (is_course_teacher or is_enrolled_student or is_course_grader):
        return redirect("course_list")

    return assignment_page(request, course, is_course_teacher, is_course_grader=is_course_grader,)


@login_required
def assignment_download(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    is_course_grader = is_grader_of(request, course)
    is_course_teacher = is_teacher_of(request, course)
    is_enrolled_student = (request.user.role == "student"
                           and course.enrollments.filter(student=request.user).exists())

    if not (is_course_teacher or is_enrolled_student or is_course_grader):
        return redirect("course_list")

    assignment = get_object_or_404(visible_assignments(course, is_course_teacher), pk=assignment_id)

    if not assignment.attachment:
        raise Http404("This assignment has no file.")

    return FileResponse(
        assignment.attachment.open("rb"),
        as_attachment=True,
        filename=os.path.basename(assignment.attachment.name),
    )


@login_required
@require_POST
def assignment_submit(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    is_enrolled_student = (request.user.role == "student"
                           and course.enrollments.filter(student=request.user).exists())

    if not is_enrolled_student:
        return redirect("course_list")

    assignment = get_object_or_404(
        course.assignments,
        pk=assignment_id,
        status=Assignment.Status.PUBLISHED,
    )
    list_url = reverse("assignment_list", args=[course.id])

    if Submission.objects.filter(assignment=assignment, student=request.user).exists():
        return redirect(f"{list_url}?submitted={assignment.id}")

    uploaded = request.FILES.get("file")
    if not uploaded:
        return redirect(f"{list_url}?missing={assignment.id}")

    comment = request.POST.get("comment", "").strip()
    if len(comment) > COMMENT_MAX_LENGTH:
        return redirect(f"{list_url}?toolong={assignment.id}")

    submission = Submission.objects.create(
        assignment=assignment,
        student=request.user,
        file=uploaded,
        comment=comment,
    )
    notify_events.submission_received(submission)
    return redirect(f"{list_url}?submitted={assignment.id}")


@login_required
@require_POST
def assignment_create(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    form = AssignmentForm(request.POST, request.FILES)
    if not form.is_valid():
        return assignment_page(request, course, True, form=form)

    assignment = form.save(commit=False)
    assignment.course = course
    assignment.save()
    if assignment.status == Assignment.Status.PUBLISHED:
        notify_events.assignment_published(assignment)
    return redirect(f"{reverse('assignment_list', args=[course.id])}?created={assignment.id}")


@login_required
@require_POST
def assignment_publish(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(
        course.assignments,
        pk=assignment_id,
        status=Assignment.Status.DRAFT,
    )
    assignment.status = Assignment.Status.PUBLISHED
    assignment.save()
    notify_events.assignment_published(assignment)
    return redirect(f"{reverse('assignment_list', args=[course.id])}?published={assignment.id}")


def assignment_problems(assignment):
    links = (
        AssignmentQuestion.objects.filter(assignment=assignment)
        .select_related("question_template")
        .prefetch_related("question_template__variations")
    )
    problems = []
    for link in links:
        variation = min(link.question_template.variations.all(), key=lambda v: v.pk, default=None)
        problems.append({
            "link": link,
            "template": link.question_template,
            "variation": variation,
            "text": variation.rendered_question if variation else "",
        })
    return problems


@login_required
def assignment_document(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(course.assignments, pk=assignment_id)

    return render(
        request,
        "courses/assignments/assignment_document.html",
        {
            "course": course,
            "assignment": assignment,
            "problems": assignment_problems(assignment),
            "removed": request.GET.get("removed") == "1",
            "generated": request.GET.get("generated") == "1",
            "no_problems": request.GET.get("noproblems") == "1",
        }
    )


@login_required
@require_POST
def assignment_remove_question(request, course_id, assignment_id, link_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(
        course.assignments,
        pk=assignment_id,
        status=Assignment.Status.DRAFT,
    )
    link = get_object_or_404(AssignmentQuestion, pk=link_id, assignment=assignment)
    link.delete()
    return redirect(f"{reverse('assignment_document', args=[course.id, assignment.id])}?removed=1")


@login_required
@require_POST
def assignment_generate_files(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(
        course.assignments,
        pk=assignment_id,
        status=Assignment.Status.DRAFT,
    )
    document_url = reverse("assignment_document", args=[course.id, assignment.id])

    problems = assignment_problems(assignment)
    if not problems:
        return redirect(f"{document_url}?noproblems=1")

    generate_assignment_files(assignment, problems)
    return redirect(f"{document_url}?generated=1")


@login_required
def assignment_answer_key(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(course.assignments, pk=assignment_id)

    if not assignment.answer_key:
        raise Http404("This assignment has no answer key.")

    return FileResponse(
        assignment.answer_key.open("rb"),
        as_attachment=True,
        filename=os.path.basename(assignment.answer_key.name),
    )

@login_required
def grader_submissions(request, course_id):
    course = get_object_or_404(
        Course.objects.filter(
            graders__grader = request.user
        )if request.user.role == 'grader'
        else Course.objects.none(),
        pk = course_id
    )

    submissions = Submission.objects.filter(
        assignment__course = course,
        grading_status = Submission.GradingStatus.PENDING
    ).select_related(
        'assignment',
        'student'
    ).order_by('submitted_at')

    return render(
        request,
        'courses/grader_submissions.html',
        {
            'course': course,
            'submissions': submissions,
        }
    )

@login_required
def grader_grade_submission(request, course_id, submission_id):
    courses = (Course.objects.filter(graders__grader = request.user) if request.user.role == 'grader' else Course.objects.none())

    course = get_object_or_404(courses, pk = course_id)

    submission = get_object_or_404(Submission.objects.select_related('assignment', 'student'), pk = submission_id, assignment__course = course,)

    if request.method == 'POST':
        form = GraderScoreForm(
            request.POST,
            points_possible = submission.assignment.points_possible,
        )

        if form.is_valid():
            submission.proposed_score = form.cleaned_data['proposed_score']
            submission.grading_status = Submission.GradingStatus.REVIEW
            submission.feedback = form.cleaned_data['feedback']

            submission.save(
                update_fields = ['proposed_score', 'grading_status', 'feedback']
            )
            notify_events.grader_updated(submission, request.user)

            return redirect('grader_submissions', course_id = course.id)
    else:
        form = GraderScoreForm(
            points_possible = submission.assignment.points_possible
        )

    return render(
        request,
        'courses/grader_grade_submission.html',
        {
            'course': course,
            'submission': submission,
            'form': form,
        },
    )

@login_required
@require_GET
def grader_download_submission(request, course_id, submission_id):
    courses = (
        Course.objects.filter(graders__grader = request.user)
        if request.user.role == "grader"
        else Course.objects.none()
    )

    course = get_object_or_404(
        courses,
        pk = course_id
    )

    submission = get_object_or_404(
        Submission,
        pk = submission_id,
        assignment__course = course,
    )

    if not submission.file:
        raise Http404("No attached file on this submission.")

    try:
        uploaded_file = submission.file.open("rb")
    except (FileNotFoundError, OSError):
        raise Http404("Submission file could not be found.")

    return FileResponse(
        uploaded_file,
        as_attachment = True,
        filename = os.path.basename(submission.file.name),
    )

@login_required
@require_POST
def grade_submission(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)

    if request.user.role != "teacher" or course.teacher_id != request.user.id:
        return redirect("course_list")

    submission = get_object_or_404(
        Submission,
        pk=submission_id,
        assignment__course=course,
    )

    status = request.POST.get("grading_status", "").strip()
    feedback = request.POST.get("feedback", "").strip()
    score_text = request.POST.get("score", "").strip()

    valid_statuses = {
        Submission.GradingStatus.PENDING,
        Submission.GradingStatus.REVIEW,
        Submission.GradingStatus.FINALIZED,
        Submission.GradingStatus.EXCUSED,
    }

    if status not in valid_statuses:
        return HttpResponseBadRequest("Invalid grading status.")

    if len(feedback) > 5000:
        return HttpResponseBadRequest("Feedback is too long.")

    score = None

    if score_text:
        try:
            score = Decimal(score_text)
        except InvalidOperation:
            return HttpResponseBadRequest("Invalid score.")

        if (
            not score.is_finite()
            or score.as_tuple().exponent < -2
            or score < 0
            or score > submission.assignment.points_possible
            or score > Decimal("99999.99")
        ):
            return HttpResponseBadRequest("Score is outside the allowed range.")

    if status == Submission.GradingStatus.FINALIZED and score is None:
        return HttpResponseBadRequest("A finalized grade requires a score.")

    submission.score = score
    submission.feedback = feedback
    submission.grading_status = status

    submission.graded_at = (
        timezone.now()
        if status == Submission.GradingStatus.FINALIZED
        else None
    )

    submission.save(
        update_fields=[
            "score",
            "feedback",
            "grading_status",
            "graded_at",
        ]
    )
    notify_events.student_graded(submission)

    return redirect("course_grades", course_id=course.id)


@login_required
@require_POST
def grade_assignment_points(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if request.user.role != "teacher" or course.teacher_id != request.user.id:
        return redirect("course_list")

    assignment = get_object_or_404(
        Assignment,
        pk=assignment_id,
        course=course,
    )

    try:
        points = int(request.POST.get("points_possible", ""))
    except (ValueError, TypeError):
        return HttpResponseBadRequest("Enter a valid point value.")

    if points < 1 or points > 100000:
        return HttpResponseBadRequest("Points must be between 1 and 100000.")

    # Avoid invalidating scores that were already assigned.
    if assignment.submissions.filter(score__gt=points).exists():
        return HttpResponseBadRequest(
            "Points cannot be lower than an existing submission score."
        )

    assignment.points_possible = points
    assignment.save(update_fields=["points_possible"])

    return redirect("course_grades", course_id=course.id)


@login_required
def assignment_feedback(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)

    is_course_teacher = (
        request.user.role == "teacher"
        and course.teacher_id == request.user.id
    )

    is_enrolled_student = (
        request.user.role == "student"
        and Enrollment.objects.filter(
            course=course,
            student=request.user
        ).exists()
    )

    if not (is_course_teacher or is_enrolled_student):
        return redirect("course_list")

    submission = get_object_or_404(
        Submission.objects.select_related("assignment", "student"),
        pk=submission_id,
        assignment__course=course,
    )

    if not is_course_teacher and submission.student_id != request.user.id:
        return redirect("course_list")

    if (
        not is_course_teacher
        and submission.assignment.status == Assignment.Status.DRAFT
    ):
        return redirect("course_list")

    return render(
        request,
        "courses/assignment_feedback.html",
        {
            "course": course,
            "submission": submission,
        },
    )

@login_required
def grader_assignment_detail(request, course_id, assignment_id):
    course = get_object_or_404(
        Course.objects.filter(
            graders__grader=request.user
        ) if request.user.role == "grader"
        else Course.objects.none(),
        pk=course_id,
    )

    assignment = get_object_or_404(
        visible_assignments(course, False),
        pk=assignment_id,
    )

    return render(
        request,
        "courses/assignments/grader_assignment_detail.html",
        {
            "course": course,
            "assignment": assignment,
        },
    )


STAFF_STATUS_FILTERS = [
    (Assignment.Status.DRAFT, "Draft"),
    (Assignment.Status.PUBLISHED, "Open"),
    (Assignment.Status.CLOSED, "Closed"),
]
STUDENT_STATUS_FILTERS = [
    (Assignment.Status.PUBLISHED, "Open"),
    (Assignment.Status.CLOSED, "Closed"),
]


def assignment_matches(query, assignment):
    title = assignment.title.lower()
    if query in title:
        return True
    if SequenceMatcher(None, query, title).ratio() >= 0.6:
        return True
    return any(
        SequenceMatcher(None, query, word).ratio() >= 0.75
        for word in title.split()
    )


def filter_assignments(request, assignments):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    due = request.GET.get("due", "")
    now = timezone.now()

    if query:
        assignments = [a for a in assignments if assignment_matches(query.lower(), a)]
    if status in Assignment.Status.values:
        assignments = [a for a in assignments if a.status == status]
    if due == "week":
        assignments = [a for a in assignments if a.due_at and now <= a.due_at <= now + timedelta(days=7)]
    elif due == "upcoming":
        assignments = [a for a in assignments if a.due_at and a.due_at >= now]
    elif due == "past":
        assignments = [a for a in assignments if a.due_at and a.due_at < now]
    elif due == "none":
        assignments = [a for a in assignments if not a.due_at]

    filters = {
        "q": query,
        "status": status,
        "due": due,
        "active": bool(query or status or due),
    }
    return assignments, filters


def assignment_edit_form(assignment, *args):
    form = AssignmentForm(*args, instance=assignment)
    if assignment.status == Assignment.Status.CLOSED:
        form.fields["status"].choices = [
            *form.fields["status"].choices,
            (Assignment.Status.CLOSED, "Closed"),
        ]
    return form


@login_required
def assignment_edit(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(course.assignments, pk=assignment_id)
    was_published = assignment.status == Assignment.Status.PUBLISHED

    if request.method == "POST":
        form = assignment_edit_form(assignment, request.POST, request.FILES)
        if form.is_valid():
            assignment = form.save()
            if not was_published and assignment.status == Assignment.Status.PUBLISHED:
                notify_events.assignment_published(assignment)
            return redirect(f"{reverse('assignment_list', args=[course.id])}?updated={assignment.id}")
    else:
        form = assignment_edit_form(assignment)

    return render(
        request,
        "courses/assignments/assignment_edit.html",
        {
            "course": course,
            "assignment": assignment,
            "form": form,
        },
    )


@login_required
@require_POST
def assignment_unpublish(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(
        course.assignments,
        pk=assignment_id,
        status=Assignment.Status.PUBLISHED,
    )
    assignment.status = Assignment.Status.DRAFT
    assignment.save(update_fields=["status", "updated_at"])
    return redirect(f"{reverse('assignment_list', args=[course.id])}?unpublished={assignment.id}")


@login_required
@require_POST
def assignment_delete(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(course.assignments, pk=assignment_id)
    list_url = reverse("assignment_list", args=[course.id])

    if assignment.submissions.exists():
        return redirect(f"{list_url}?deleteblocked=1")

    try:
        assignment.delete()
    except ProtectedError:
        return redirect(f"{list_url}?deleteblocked=1")

    return redirect(f"{list_url}?deleted=1")


@login_required
def assignment_submissions(request, course_id, assignment_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    assignment = get_object_or_404(course.assignments, pk=assignment_id)
    submissions = {
        submission.student_id: submission
        for submission in assignment.submissions.all()
    }

    rows = [
        {
            "student": enrollment.student,
            "submission": submissions.get(enrollment.student_id),
        }
        for enrollment in course.enrollments.select_related("student")
    ]
    rows.sort(key=lambda row: (row["student"].get_full_name() or row["student"].email).lower())

    return render(
        request,
        "courses/assignments/assignment_submissions.html",
        {
            "course": course,
            "assignment": assignment,
            "rows": rows,
            "submitted_count": sum(1 for row in rows if row["submission"]),
        },
    )


@login_required
@require_GET
def assignment_submission_download(request, course_id, assignment_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request, course):
        return redirect("course_list")

    submission = get_object_or_404(
        Submission,
        pk=submission_id,
        assignment_id=assignment_id,
        assignment__course=course,
    )

    if not submission.file:
        raise Http404("No attached file on this submission.")

    try:
        uploaded_file = submission.file.open("rb")
    except (FileNotFoundError, OSError):
        raise Http404("Submission file could not be found.")

    return FileResponse(
        uploaded_file,
        as_attachment=True,
        filename=os.path.basename(submission.file.name),
    )
