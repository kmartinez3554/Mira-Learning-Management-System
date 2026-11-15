
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Max
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from courses.models import Course
from .forms import DiscussionForm, DiscussionReplyForm
from .models import Discussion, DiscussionRead


def get_discussion_access(request, course_id):
    """
    Only the course teacher and enrolled students can access discussions.
    Graders are not allowed.
    """
    course = get_object_or_404(Course, pk=course_id)
    user = request.user

    is_teacher = (
        user.role == "teacher"
        and course.teacher_id == user.id
    )

    is_student = (
        user.role == "student"
        and course.enrollments.filter(student=user).exists()
    )

    if not (is_teacher or is_student):
        raise PermissionDenied("You cannot access this course's discussions.")

    return course, is_teacher


def get_visible_discussion(course, discussion_id, is_teacher):
    discussions = Discussion.objects.filter(course=course)

    if not is_teacher:
        discussions = discussions.filter(
            status=Discussion.Status.PUBLISHED
        )

    return get_object_or_404(discussions, pk=discussion_id)


@login_required
def discussion_list(request, course_id):
    course, is_teacher = get_discussion_access(request, course_id)

    discussions = Discussion.objects.filter(course=course)

    if not is_teacher:
        discussions = discussions.filter(
            status=Discussion.Status.PUBLISHED
        )

    discussions = list(
        discussions.annotate(
            latest_reply_at=Max("replies__created_at")
        ).order_by("-created_at")
    )

    read_records = {
        record.discussion_id: record.last_read_at
        for record in DiscussionRead.objects.filter(
            user=request.user,
            discussion__course=course,
        )
    }

    for discussion in discussions:
        last_activity = discussion.updated_at

        if (
            discussion.latest_reply_at
            and discussion.latest_reply_at > last_activity
        ):
            last_activity = discussion.latest_reply_at

        last_read = read_records.get(discussion.id)

        discussion.is_unread = (
            last_read is None or last_activity > last_read
        )

    return render(
        request,
        "discussions/discussion_list.html",
        {
            "course": course,
            "discussions": discussions,
            "is_teacher": is_teacher,
        },
    )


@login_required
def discussion_create(request, course_id):
    course, is_teacher = get_discussion_access(request, course_id)

    if not is_teacher:
        raise PermissionDenied("Only teachers can create discussions.")

    if request.method == "POST":
        form = DiscussionForm(request.POST, request.FILES)

        if form.is_valid():
            discussion = form.save(commit=False)
            discussion.course = course
            discussion.author = request.user
            discussion.status = Discussion.Status.DRAFT
            discussion.save()

            return redirect(
                "discussion_detail",
                course_id=course.id,
                discussion_id=discussion.id,
            )
    else:
        form = DiscussionForm()

    return render(
        request,
        "discussions/discussion_form.html",
        {
            "course": course,
            "form": form,
            "heading": "Create Discussion",
        },
    )


@login_required
def discussion_detail(request, course_id, discussion_id):
    course, is_teacher = get_discussion_access(request, course_id)

    discussion = get_visible_discussion(
        course, discussion_id, is_teacher
    )

    replies = discussion.replies.select_related(
        "author"
    ).order_by("created_at")

    # Mark the discussion as read when the user opens it.
    DiscussionRead.objects.update_or_create(
        discussion=discussion,
        user=request.user,
        defaults={"last_read_at": timezone.now()},
    )

    return render(
        request,
        "discussions/discussion_detail.html",
        {
            "course": course,
            "discussion": discussion,
            "replies": replies,
            "is_teacher": is_teacher,
            "reply_form": DiscussionReplyForm(),
        },
    )


@login_required
def discussion_edit(request, course_id, discussion_id):
    course, is_teacher = get_discussion_access(request, course_id)

    if not is_teacher:
        raise PermissionDenied("Only teachers can edit discussions.")

    discussion = get_visible_discussion(
        course, discussion_id, is_teacher
    )

    if request.method == "POST":
        form = DiscussionForm(
            request.POST,
            request.FILES,
            instance=discussion,
        )

        if form.is_valid():
            form.save()
            return redirect(
                "discussion_detail",
                course_id=course.id,
                discussion_id=discussion.id,
            )
    else:
        form = DiscussionForm(instance=discussion)

    return render(
        request,
        "discussions/discussion_form.html",
        {
            "course": course,
            "discussion": discussion,
            "form": form,
            "heading": "Edit Discussion",
        },
    )


@login_required
@require_POST
def discussion_publish(request, course_id, discussion_id):
    course, is_teacher = get_discussion_access(request, course_id)

    if not is_teacher:
        raise PermissionDenied("Only teachers can publish discussions.")

    discussion = get_visible_discussion(
        course, discussion_id, is_teacher
    )

    discussion.status = Discussion.Status.PUBLISHED
    discussion.save(update_fields=["status", "updated_at"])

    return redirect(
        "discussion_detail",
        course_id=course.id,
        discussion_id=discussion.id,
    )


@login_required
@require_POST
def discussion_unpublish(request, course_id, discussion_id):
    course, is_teacher = get_discussion_access(request, course_id)

    if not is_teacher:
        raise PermissionDenied("Only teachers can unpublish discussions.")

    discussion = get_visible_discussion(
        course, discussion_id, is_teacher
    )

    discussion.status = Discussion.Status.DRAFT
    discussion.save(update_fields=["status", "updated_at"])

    return redirect(
        "discussion_detail",
        course_id=course.id,
        discussion_id=discussion.id,
    )


@login_required
@require_POST
def discussion_reply(request, course_id, discussion_id):
    course, is_teacher = get_discussion_access(request, course_id)

    if is_teacher:
        raise PermissionDenied("Only students can reply to discussions.")

    discussion = get_visible_discussion(
        course, discussion_id, is_teacher
    )

    form = DiscussionReplyForm(request.POST)

    if form.is_valid():
        reply = form.save(commit=False)
        reply.discussion = discussion
        reply.author = request.user
        reply.save()

        DiscussionRead.objects.update_or_create(
            discussion=discussion,
            user=request.user,
            defaults={"last_read_at": timezone.now()},
        )

    return redirect(
        "discussion_detail",
        course_id=course.id,
        discussion_id=discussion.id,
    )


@login_required
def discussion_attachment(request, course_id, discussion_id):
    course, is_teacher = get_discussion_access(request, course_id)

    discussion = get_visible_discussion(
        course, discussion_id, is_teacher
    )

    if not discussion.attachment:
        raise Http404("No attachment found.")

    return FileResponse(
        discussion.attachment.open("rb"),
        as_attachment=True,
    )
