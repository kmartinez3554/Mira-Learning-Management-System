from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, render, redirect

from courses.models import Course
from assessments.models import Assignment

from .models import QuestionTemplate, AssignmentQuestion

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

    #pull filters
    topic = request.GET.get('topic', '').strip() 
    difficulty = request.GET.get('difficulty', '')
    subject = request.GET.get('subject', '').strip()
    unit = request.GET.get('unit', '').strip()
    sort = request.GET.get('sort', 'topic') 

    #apply filters
    if topic:
        templates = templates.filter(topic__icontains=topic)
    if difficulty:
        templates = templates.filter(difficulty=difficulty)
    if subject:
        templates = templates.filter(subject__icontains=subject)
    if unit:
        templates = templates.filter(unit__icontains=unit)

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

    # to HTML template
    context = {
        "course": course,
        "templates": templates,
        "topic": topic,
        "difficulty": difficulty,
        "difficulty_choices": QuestionTemplate.Difficulty.choices,
        "subject": subject,
        "unit": unit,
        "sort": sort,
        "draft_assignments": draft_assignments,
    }

    return render(request, 'question_bank/list.html', context)