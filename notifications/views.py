from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from courses.models import Course

from .events import students_of
from .models import Notification
from .services import notify

TITLE_MAX_LENGTH = 200
MESSAGE_MAX_LENGTH = 2000


def is_teacher_of(user, course):
    return user.role == "teacher" and course.teacher_id == user.id


def can_view(user, course):
    if user.role == "teacher":
        return course.teacher_id == user.id
    if user.role == "student":
        return course.enrollments.filter(student=user).exists()
    if user.role == "grader":
        return course.graders.filter(grader=user).exists()
    return False


def int_param(request, name):
    try:
        return int(request.GET.get(name, ""))
    except ValueError:
        return None


@login_required
def notification_list(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    if not can_view(request.user, course):
        return redirect("course_list")

    sort = request.GET.get("sort", "newest")
    if sort not in ("newest", "oldest"):
        sort = "newest"
    order = ("created_at", "id") if sort == "oldest" else ("-created_at", "-id")

    notifications = list(
        Notification.objects.filter(recipient=request.user, course=course).order_by(*order)
    )
    Notification.objects.filter(
        pk__in=[notification.pk for notification in notifications if not notification.is_read]
    ).update(is_read=True)

    is_course_teacher = is_teacher_of(request.user, course)

    return render(
        request,
        "notifications/notification_list.html",
        {
            "course": course,
            "notifications": notifications,
            "sort": sort,
            "is_course_teacher": is_course_teacher,
            "students": students_of(course) if is_course_teacher else [],
            "sent": int_param(request, "sent"),
            "deleted": request.GET.get("deleted") == "1",
            "send_error": request.GET.get("senderror") == "1",
        },
    )


@login_required
@require_POST
def notification_delete(request, course_id, notification_id):
    notification = get_object_or_404(
        Notification, pk=notification_id, course_id=course_id, recipient=request.user
    )
    notification.delete()
    return redirect(f"{reverse('notification_list', args=[course_id])}?deleted=1")


@login_required
@require_POST
def notification_send(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    if not is_teacher_of(request.user, course):
        return redirect("course_list")

    list_url = reverse("notification_list", args=[course.id])
    title = request.POST.get("title", "").strip()
    message = request.POST.get("message", "").strip()
    recipient = request.POST.get("recipient", "all")

    if not title or len(title) > TITLE_MAX_LENGTH or len(message) > MESSAGE_MAX_LENGTH:
        return redirect(f"{list_url}?senderror=1")

    students = students_of(course)
    if recipient != "all":
        students = [student for student in students if str(student.pk) == recipient]

    if not students:
        return redirect(f"{list_url}?senderror=1")

    notify(students, course, title, message, list_url)
    return redirect(f"{list_url}?sent={len(students)}")