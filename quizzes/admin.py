from django.contrib import admin
from .models import Quiz, QuizQuestion, QuizAttempt, QuizQuestionTiming


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'status', 'due_at', 'weight')
    list_filter = ('status', 'course')
    search_fields = ('title', 'course__name')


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


@admin.register(QuizQuestionTiming)
class QuizQuestionTimingAdmin(admin.ModelAdmin):
    list_display = (
        "course", "quiz", "student", "attempt_number",
        "question_position", "seconds", "visit_count", "opened_at",
    )
    list_filter = (
        "attempt__quiz__course",
        "attempt__quiz",
        ("attempt__student", admin.RelatedOnlyFieldListFilter),
        "attempt__attempt_number",
    )
    search_fields = ("attempt__student__email", "attempt__quiz__title")
    list_select_related = (
        "attempt__student", "attempt__quiz", "attempt__quiz__course", "question",
    )
    ordering = (
        "attempt__quiz__course__name",
        "attempt__quiz__title",
        "attempt__student__last_name",
        "attempt__student__first_name",
        "attempt__attempt_number",
        "question__position",
    )

    @admin.display(description="Course", ordering="attempt__quiz__course__name")
    def course(self, obj):
        return obj.attempt.quiz.course

    @admin.display(description="Quiz", ordering="attempt__quiz__title")
    def quiz(self, obj):
        return obj.attempt.quiz

    @admin.display(description="Student", ordering="attempt__student__last_name")
    def student(self, obj):
        return obj.attempt.student

    @admin.display(description="Attempt", ordering="attempt__attempt_number")
    def attempt_number(self, obj):
        return obj.attempt.attempt_number

    @admin.display(description="Question", ordering="question__position")
    def question_position(self, obj):
        return obj.question.position