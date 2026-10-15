from django.db import models

class QuestionTemplate(models.Model):

    class ProblemType(models.TextChoices):
        MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
        TRUE_FALSE = "true_false", "True/False"
        SHORT_ANSWER = "short_answer", "Short Answer"

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    # All template questions are shared
    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="question_templates",
    )

    problem_type = models.CharField(
        max_length=20,
        choices=ProblemType.choices,
    )

    subject = models.CharField(max_length=100)
    unit = models.CharField(max_length=100, blank=True)
    topic = models.CharField(max_length=100)

    formula = models.JSONField(default=dict)
    answer_template = models.JSONField(default=dict)

    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.EASY,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.topic} - {self.get_difficulty_display()}"

class TemplateVariation(models.Model):
    question_template = models.ForeignKey(
        QuestionTemplate,
        on_delete=models.CASCADE,
        related_name="variations",
    )

    parameters = models.JSONField(default=dict)
    correct_answer = models.JSONField(default=dict)
    rendered_question = models.TextField()

    def __str__(self):
        return f"Variation {self.pk} of Template {self.question_template_id}"
