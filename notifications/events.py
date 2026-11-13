from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from .models import Notification
from .services import notify

FAILING_GRADE = Decimal("50")


def students_of(course):
    return [enrollment.student for enrollment in course.enrollments.select_related("student")]


def graders_of(course):
    return [link.grader for link in course.graders.select_related("grader")]


def due_text(item):
    if not item.due_at:
        return ""
    return f" Due {timezone.localtime(item.due_at):%b %d, %Y %I:%M %p}."


def assignment_published(assignment):
    course = assignment.course
    notify(
        students_of(course),
        course,
        f"New assignment: {assignment.title}",
        f"{assignment.title} was posted in {course}.{due_text(assignment)}",
        reverse("assignment_list", args=[course.id]),
    )


def quiz_published(quiz):
    course = quiz.course
    notify(
        students_of(course),
        course,
        f"New quiz: {quiz.title}",
        f"{quiz.title} was posted in {course}.{due_text(quiz)}",
        reverse("quizzes:quiz_detail", args=[course.id, quiz.id]),
    )


def submission_received(submission):
    assignment = submission.assignment
    course = assignment.course
    title = f"New submission: {assignment.title}"
    message = f"{submission.student} submitted {assignment.title}."
    notify([course.teacher], course, title, message, reverse("course_grades", args=[course.id]))
    notify(graders_of(course), course, title, message, reverse("grader_submissions", args=[course.id]))


def grader_updated(submission, grader):
    assignment = submission.assignment
    course = assignment.course
    notify(
        [course.teacher],
        course,
        f"Grade proposed: {assignment.title}",
        f"{grader} proposed {submission.proposed_score} / {assignment.points_possible} for {submission.student}.",
        reverse("course_grades", args=[course.id]),
    )


def student_graded(submission):
    assignment = submission.assignment
    course = assignment.course

    if submission.grading_status == "excused":
        message = f"You were excused from {assignment.title}."
    elif submission.score is not None:
        message = f"Your grade for {assignment.title} is {submission.score} / {assignment.points_possible}."
    elif submission.feedback:
        message = f"Your teacher left feedback on {assignment.title}."
    else:
        return

    if submission.feedback:
        message = f"{message}\n\nFeedback: {submission.feedback}"

    notify(
        [submission.student],
        course,
        f"Grade updated: {assignment.title}",
        message,
        reverse("assignment_feedback", args=[course.id, submission.id]),
    )
    check_failing(course, submission.student)


def check_failing(course, student):
    from assessments.services import calculate_course_grade

    grade = calculate_course_grade(course, student)["overall_grade"]
    if grade is None or Decimal(str(grade)) >= FAILING_GRADE:
        return

    title = f"{student} is below 50%"
    already_alerted = Notification.objects.filter(
        recipient=course.teacher, course=course, title=title, is_read=False
    ).exists()
    if already_alerted:
        return

    notify(
        [course.teacher],
        course,
        title,
        f"{student}'s grade in {course} is {grade}%.",
        reverse("course_grades", args=[course.id]),
    )