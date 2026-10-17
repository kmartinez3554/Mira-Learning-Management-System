from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from courses.models import Course
from.models import QuestionTemplate

@login_required
def question_bank(request, course_id):
    #teacher access only to Question Bank
    if request.user.role != 'teacher':
        raise Http404("Access denied.")

    #verify course and teacher
    course = get_object_or_404(Course, id=course_id, teacher=request.user)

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
    }

    return render(request, 'question_bank/list.html', context)