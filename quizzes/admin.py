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
    readonly_fields = ("question_results",)


class StudentTimingFilter(admin.SimpleListFilter):
    title = "student"
    parameter_name = "student"

    def lookups(self, request, model_admin):
        rows = (
            model_admin.get_queryset(request)
            .order_by(
                "attempt__student__last_name",
                "attempt__student__first_name",
            )
            .values_list(
                "attempt__student_id",
                "attempt__student__last_name",
                "attempt__student__first_name",
                "attempt__student__email",
            )
            .distinct()
        )
        return [
            (student_id, f"{last_name}, {first_name}".strip(", ") or email)
            for student_id, last_name, first_name, email in rows
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(attempt__student_id=self.value())
        return queryset


@admin.register(QuizQuestionTiming)
class QuizQuestionTimingAdmin(admin.ModelAdmin):
    list_display = (
        "course", "quiz", "student", "attempt_number",
        "question_position", "seconds", "visit_count", "segment_started",
        "first_opened",
    )
    list_filter = (
        "attempt__quiz__course",
        "attempt__quiz",
        StudentTimingFilter,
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

    @admin.display(description="Segment started", ordering="opened_at")
    def segment_started(self, obj):
        return obj.opened_at

    @admin.display(description="First opened", ordering="first_opened_at")
    def first_opened(self, obj):
        return obj.first_opened_at
