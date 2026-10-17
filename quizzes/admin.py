from django.contrib import admin
from .models import Quiz, QuizQuestion, QuizAttempt

admin.site.register(Quiz)
admin.site.register(QuizQuestion)

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "student", "quiz", "attempt_number",
        "status", "grading_status", "score",
    )
    list_filter = ("status", "grading_status", "quiz__course")
    search_fields = ("student__email", "quiz__title")
    list_select_related = ("student", "quiz")