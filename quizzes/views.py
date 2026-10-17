from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from courses.models import Course
# Create your views here.

@login_required
def view_all_quizzes(request, course_id):
    
    course = get_object_or_404(Course, pk=course_id)
    is_course_teacher = (request.user.role == "teacher" and course.teacher_id == request.user.id)
    is_enrolled_student = (request.user.role == "student" 
                               and course.enrollments.filter(student=request.user).exists())
    
    if not (is_course_teacher or is_enrolled_student):
        return redirect("course_list")
    
    return render(request, 'viewAllQuizzes.html', {'course': course})