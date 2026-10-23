from django.core.files.base import ContentFile
from django.utils import timezone
from django.utils.text import slugify

NO_ANSWER = "No answer available"


def format_answer(answer):
    if answer is None:
        return ""
    if isinstance(answer, dict):
        if len(answer) == 1:
            return format_answer(next(iter(answer.values())))
        return ", ".join(f"{key}: {format_answer(value)}" for key, value in answer.items())
    if isinstance(answer, (list, tuple)):
        return ", ".join(format_answer(value) for value in answer)
    return str(answer)


def header_lines(assignment, title):
    course = assignment.course
    lines = [
        title,
        f"{course.name} - Section {course.section}",
        f"Points: {assignment.points_possible}",
    ]
    if assignment.due_at:
        lines.append(f"Due: {timezone.localtime(assignment.due_at):%b %d, %Y %I:%M %p}")
    if assignment.description:
        lines += ["", assignment.description]
    lines.append("")
    return lines


def build_assignment_text(assignment, problems):
    lines = header_lines(assignment, assignment.title)
    lines += ["Name: ______________________________", ""]
    for number, problem in enumerate(problems, start=1):
        question = problem["text"] or problem["template"].topic
        lines += [f"{number}. {question}", "", ""]
    return "\n".join(lines).rstrip() + "\n"


def build_answer_key_text(assignment, problems):
    lines = header_lines(assignment, f"{assignment.title} - ANSWER KEY")
    for number, problem in enumerate(problems, start=1):
        variation = problem["variation"]
        answer = format_answer(variation.correct_answer) if variation else ""
        lines.append(f"{number}. {answer or NO_ANSWER}")
    return "\n".join(lines).rstrip() + "\n"


def generate_assignment_files(assignment, problems):
    base = slugify(assignment.title) or "assignment"

    if assignment.attachment:
        assignment.attachment.delete(save=False)
    if assignment.answer_key:
        assignment.answer_key.delete(save=False)

    assignment.attachment.save(
        f"{base}_Assignment.txt",
        ContentFile(build_assignment_text(assignment, problems).encode("utf-8")),
        save=False,
    )
    assignment.answer_key.save(
        f"{base}_ANSWER_KEY.txt",
        ContentFile(build_answer_key_text(assignment, problems).encode("utf-8")),
        save=False,
    )
    assignment.save()