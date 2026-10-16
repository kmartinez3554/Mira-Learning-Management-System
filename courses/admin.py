from django.contrib import admin

from .models import Course, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'name', 'section', 'teacher', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('course_code', 'name', 'section', 'teacher__email')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrolled_at')
    list_filter = ('course',)
    search_fields = ('student__email', 'course__name', 'course__section')
