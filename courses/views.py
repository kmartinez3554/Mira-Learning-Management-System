from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from .models import Course

@login_required(login_url='login')
def course_list(request):
    if request.user.role == 'teacher':
        courses = Course.objects.filter(
            teacher = request.user,
            is_active = True
        )
    else:
        courses = Course.objects.filter(
            enrollments__student = request.user,
            is_active = True
        )

    return render(
        request, 'courses/course_list.html', {'courses': courses}
    )