from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Course

@login_required(login_url='login')
def course_list(request):
    if request.user.role == 'teacher':
        courses = Course.objects.filter(
            teacher = request.user
        )
    else:
        courses = Course.objects.filter(
            enrollments__student = request.user
        )
    
    search_query = request.GET.get('search', '').strip()

    if search_query:
        courses = courses.filter(
            Q(name__icontains = search_query) | Q(section__icontains = search_query)
        )

    active_courses = courses.filter(is_active = True)
    inactive_courses = courses.filter(is_active = False)

    return render(
        request, 'courses/course_list.html', {
            'active_courses': active_courses,
            'inactive_courses': inactive_courses,
            'search_query': search_query,
            }
    )