from difflib import SequenceMatcher

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, render, redirect

from courses.models import Course
from assessments.models import Assignment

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
    #teacher access only to Question Bank
    if request.user.role != 'teacher':
        raise Http404("Access denied.")

    #verify course and teacher
    course = get_object_or_404(Course, id=course_id, teacher=request.user)

    # Handle a teacher adding a question to an assignment.
    if request.method == "POST":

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

    #Get all templates from shared question bank
    templates = QuestionTemplate.objects.prefetch_related("variations")

    
    # Pull filters from the webpage.
    search = request.GET.get("search", "").strip()
    topic = request.GET.get("topic", "").strip()
    difficulty = request.GET.get("difficulty", "")
    subject = request.GET.get("subject", "").strip()
    unit = request.GET.get("unit", "").strip()
    sort = request.GET.get("sort", "topic")


    
    # Apply the existing filters.
    if topic:
        templates = templates.filter(topic__icontains=topic)

    if difficulty:
        templates = templates.filter(difficulty=difficulty)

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

    #allowed sort fields
    sort_options = {
    'topic': 'topic',
    'difficulty': 'difficulty',
    'subject': 'subject',
    'subject_desc': '-subject',
    'unit': 'unit',
    'newest': '-created_at',
    }

    sort_field = sort_options.get(sort, 'topic')
    templates = templates.order_by(sort_field, "id")

    # Find draft assignments belonging to this course.
    draft_assignments = Assignment.objects.filter(
        course=course,
        status=Assignment.Status.DRAFT,
    ).order_by("title")

  
    # Send data to the HTML template.
    context = {
        "course": course,
        "templates": templates,
        "search": search,
        "topic": topic,
        "difficulty": difficulty,
        "difficulty_choices": QuestionTemplate.Difficulty.choices,
        "subject": subject,
        "unit": unit,
        "sort": sort,
        "draft_assignments": draft_assignments,
    }


    return render(request, 'question_bank/list.html', context)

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