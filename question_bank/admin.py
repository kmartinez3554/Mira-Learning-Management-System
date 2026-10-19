from django.contrib import admin

from .models import QuestionTemplate, TemplateVariation, AssignmentQuestion

@admin.register(QuestionTemplate)
class QuestionTemplateAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "topic",
        "subject",
        "unit",
        "problem_type",
        "difficulty",
        "course",
    )

    list_filter = (
        "subject",
        "unit",
        "topic",
        "difficulty",
        "problem_type",
    )

    search_fields = (
        "topic",
        "subject",
        "unit",
    )

@admin.register(TemplateVariation)
class TemplateVariationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "question_template",
        "rendered_question",
        "correct_answer",
    )
    
    search_fields = (
        "rendered_question",
    )

@admin.register(AssignmentQuestion)
class AssignmentQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "assignment",
        "question_template",
        "added_at",
    )

    list_filter = (
        "assignment__course",
    )