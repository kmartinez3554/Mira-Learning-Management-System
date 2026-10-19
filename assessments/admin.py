from django.contrib import admin

from .models import Assignment, Submission


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'status', 'due_at', 'points_possible')
    list_filter = ('status', 'course')
    search_fields = ('title', 'course__name', 'course__section')

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = (
        "student", "assignment", "score",
        "grading_status", "submitted_at",
    )
    list_filter = ("grading_status", "assignment__course")
    search_fields = ("student__email", "assignment__title")
    list_select_related = ("student", "assignment")
