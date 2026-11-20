from difflib import SequenceMatcher

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Case, When, Value, IntegerField
from django.http import Http404
from django.shortcuts import get_object_or_404, render, redirect

from courses.models import Course
from assessments.models import Assignment
from quizzes.models import Quiz, QuizQuestion

from .models import QuestionTemplate, AssignmentQuestion
from .forms import QuestionBankAssignmentForm


def fuzzy_matches(search, text):
    search = search.casefold().strip()
    text = (text or "").casefold()

    # Keep ordinary substring searches working (example: "algeb").
    if search in text:
        return True

    # Very short searches produce too many accidental matches.
    if len(search) < 3:
        return False

    # Compare with the full text and its individual words.
    for option in [text] + text.split():
        similarity = SequenceMatcher(None, search, option).ratio()
        if similarity >= 0.8:
            return True

    return False


@login_required
def question_bank(request, course_id):
    # Teacher access only to Question Bank.
    if request.user.role != 'teacher':
        raise Http404("Access denied.")

    # Verify the course belongs to this teacher.
    course = get_object_or_404(Course, id=course_id, teacher=request.user)

    # Handle adding a question to a quiz or assignment.
    if request.method == "POST":

        # KAN-290: Add a Question Bank template to a draft quiz.
        if "quiz_id" in request.POST:

            quiz_id = request.POST.get("quiz_id", "")
            template_id = request.POST.get("question_template_id", "")

            # Make sure the submitted IDs are valid numbers.
            if not quiz_id.isdigit() or not template_id.isdigit():
                messages.error(request, "Please select a valid quiz.")
                return redirect("question_bank:list", course_id=course.id)

            # Only allow draft quizzes from the teacher's course.
            quiz = get_object_or_404(
                Quiz,
                id=quiz_id,
                course=course,
                status=Quiz.Status.DRAFT,
            )

            # Find the selected question template.
            template = get_object_or_404(
                QuestionTemplate,
                id=template_id,
            )

            # Use the first saved question variation.
            variation = template.variations.first()

            if variation is None:
                messages.error(
                    request,
                    "This question template has no variations available."
                )

            elif quiz.questions.filter(question_template=template).exists():
                messages.error(
                    request,
                    "This question is already in the selected quiz."
                )

            else:
                with transaction.atomic():
                    QuizQuestion.objects.create(
                        quiz=quiz,
                        question_template=template,
                        template_variation=variation,
                        position=quiz.questions.count() + 1,
                    )

                messages.success(
                    request,
                    f'Added "{template.topic}" to "{quiz.title}".'
                )

            # Return to Question Bank instead of the Quiz page.
            return redirect("question_bank:list", course_id=course.id)

        # Existing functionality: add a question to an assignment.
        # Read the submitted IDs.
        assignment_id = request.POST.get("assignment_id", "")
        template_id = request.POST.get("question_template_id", "")

        # Make sure both IDs are valid numbers.
        if not assignment_id.isdigit() or not template_id.isdigit():
            messages.error(request, "Please select a valid assignment.")
            return redirect("question_bank:list", course_id=course.id)

        # The assignment must belong to this course
        # and must still be a draft.
        assignment = get_object_or_404(
            Assignment,
            id=assignment_id,
            course=course,
            status=Assignment.Status.DRAFT,
        )

        # Find the selected template in the shared bank.
        template = get_object_or_404(
            QuestionTemplate,
            id=template_id,
        )

        # Save the connection if it does not already exist.
        selected_question, created = AssignmentQuestion.objects.get_or_create(
            assignment=assignment,
            question_template=template,
        )

        if created:
            messages.success(
                request,
                "Question template added to the assignment!"
            )
        else:
            messages.info(
                request,
                "This question template is already in the assignment."
            )

        return redirect("question_bank:list", course_id=course.id)

    # Get all templates from shared question bank
    templates = QuestionTemplate.objects.prefetch_related("variations")

    # Pull filters from the webpage.
    search = request.GET.get("search", "").strip()
    topic = request.GET.get("topic", "").strip()
    difficulty = request.GET.get("difficulty", "")
    problem_type = request.GET.get("problem_type", "").strip()
    subject = request.GET.get("subject", "").strip()
    unit = request.GET.get("unit", "").strip()
    sort = request.GET.get("sort", "topic")

    # Get all available subjects for the dropdown
    subject_options = (
        templates.exclude(subject="")
        .order_by("subject")
        .values_list("subject", flat=True)
        .distinct()
    )

    # Start with all available topics
    topic_templates = templates

    # If a subject is selected show the topics for that subject
    if subject:
        topic_templates = topic_templates.filter(
            subject__icontains=subject
        )

    # Get the available topics for the dropdown
    topic_options = (
        topic_templates.exclude(topic="")
        .order_by("topic")
        .values_list("topic", flat=True)
        .distinct()
    )

    # Apply the existing filters
    if topic:
        templates = templates.filter(topic__icontains=topic)

    if difficulty:
        templates = templates.filter(difficulty=difficulty)

    if problem_type:
        templates = templates.filter(problem_type=problem_type)

    if subject:
        templates = templates.filter(subject__icontains=subject)

    if unit:
        templates = templates.filter(unit__icontains=unit)

    # KAN-359: Apply fuzzy search.
    if search:
        matching_ids = []

        # Look through templates that passed the normal filters.
        for template in templates.values(
            "id", "subject", "topic", "unit"
        ):

            # Check whether any searchable field is similar.
            if (
                fuzzy_matches(search, template["subject"])
                or fuzzy_matches(search, template["topic"])
                or fuzzy_matches(search, template["unit"])
            ):
                # Save the ID of this matching template.
                matching_ids.append(template["id"])

        # Only display templates that matched the search.
        templates = templates.filter(id__in=matching_ids)

    # Allowed sort fields.
    sort_options = {
        "topic": "topic",
        "difficulty": "difficulty",
        "subject": "subject",
        "subject_desc": "-subject",
        "unit": "unit",
        "newest": "-created_at",
    }

    if sort == "difficulty":
        # Define the educational order:
        # Easy = 1, Medium = 2, Hard = 3
        templates = templates.annotate(
            difficulty_rank=Case(
                When(
                    difficulty=QuestionTemplate.Difficulty.EASY,
                    then=Value(1)
                ),
                When(
                    difficulty=QuestionTemplate.Difficulty.MEDIUM,
                    then=Value(2)
                ),
                When(
                    difficulty=QuestionTemplate.Difficulty.HARD,
                    then=Value(3)
                ),
                default=Value(4),
                output_field=IntegerField()
            )
        ).order_by("difficulty_rank", "id")

    else:
        # Keep the existing sorting for other options.
        sort_field = sort_options.get(sort, "topic")
        templates = templates.order_by(sort_field, "id")

    # Find draft assignments belonging to this course.
    draft_assignments = Assignment.objects.filter(
        course=course,
        status=Assignment.Status.DRAFT,
    ).order_by("title")

    # Find draft quizzes belonging to this course.
    draft_quizzes = Quiz.objects.filter(
        course=course,
        status=Quiz.Status.DRAFT,
    ).order_by("title")

    # Send data to the HTML template.
    context = {
        "course": course,
        "templates": templates,
        "search": search,
        "topic": topic,
        "topic_options": topic_options,
        "difficulty": difficulty,
        "difficulty_choices": QuestionTemplate.Difficulty.choices,
        "problem_type": problem_type,
        "problem_type_choices": QuestionTemplate.ProblemType.choices,
        "subject": subject,
        "subject_options": subject_options,
        "unit": unit,
        "sort": sort,
        "draft_assignments": draft_assignments,
        "draft_quizzes": draft_quizzes,
    }

    return render(request, "question_bank/list.html", context)


@login_required
def create_assignment(request, course_id):

    # Only teachers can create assignments.
    if request.user.role != "teacher":
        raise Http404("Access denied.")

    # Verify that the teacher owns this course.
    course = get_object_or_404(
        Course,
        id=course_id,
        teacher=request.user,
    )

    # Handle the submitted form.
    if request.method == "POST":

        form = QuestionBankAssignmentForm(request.POST)

        if form.is_valid():

            # Save the assignment and questions together.
            with transaction.atomic():

                assignment = form.save(commit=False)

                # Set the course and draft status.
                assignment.course = course
                assignment.status = Assignment.Status.DRAFT

                # Save the assignment to the database.
                assignment.save()

                # Connect each selected question template.
                for template in form.cleaned_data["question_templates"]:

                    AssignmentQuestion.objects.create(
                        assignment=assignment,
                        question_template=template,
                    )

            messages.success(
                request,
                "Assignment created with selected questions!"
            )

            return redirect(
                "question_bank:list",
                course_id=course.id,
            )

    # Handle opening the page (GET request).
    else:
        form = QuestionBankAssignmentForm()

    # Retrieve shared question templates.
    templates = QuestionTemplate.objects.prefetch_related(
        "variations"
    ).order_by("subject", "unit", "topic", "id")

    # Remember selected checkboxes if form is invalid.
    selected_ids = []

    if request.method == "POST":
        selected_ids = request.POST.getlist("question_templates")

    # Prepare the info for the HTML page.
    context = {
        "course": course,
        "form": form,
        "templates": templates,
        "selected_ids": selected_ids,
    }

    # Display Create Assignment webpage.
    return render(
        request,
        "question_bank/create_assignment.html",
        context,
)