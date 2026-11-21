from django.db import models

class QuestionTemplate(models.Model):

    class ProblemType(models.TextChoices):
        MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
        TRUE_FALSE = "true_false", "True/False"
        ARITHMETIC = "arithmetic", "Arithmetic"
        FILL_IN_BLANK = "fill_in_blank", "Fill in the Blank"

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

    formula = models.JSONField(
        default=dict,
        blank=True,
    )

    answer_template = models.JSONField(
        default=dict,
        blank=True,
    )

    # Save textbook chapter, section, and page information
    source_reference = models.JSONField(
        default=dict,
        blank=True,
    )

    # Hint help after wrong answers
    hint = models.TextField(
        blank=True,
    )

    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.EASY,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.topic} - {self.get_difficulty_display()}"

    class Meta:
        verbose_name = "Question Template"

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

    @property
    def rendered_answer(self):
        # Get the saved correct answer
        answer = self.correct_answer

        # Some answers are stored as dictionaries
        if isinstance(answer, dict):
            if "ans" in answer:
                answer = answer["ans"]
            else:
                answer = answer.get("value")

        # Handle missing or empty answers
        if answer is None or str(answer).strip() == "":
            return "Answer unavailable"

        # Display the saved answer as text.
        return str(answer)

    class Meta:
        verbose_name = "Template Variation"

class AssignmentQuestion(models.Model):
    # assignment receiving question
    assignment = models.ForeignKey(
        "assessments.Assignment",
        on_delete=models.CASCADE,
        related_name="selected_questions",
    )

    #question template selcted from bank
    question_template = models.ForeignKey(
        QuestionTemplate,
        on_delete=models.PROTECT,
        related_name="assignment_links",
    )

    #Date and time the template was added
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("added_at", "id")

        constraints = [
            models.UniqueConstraint(
                fields=["assignment", "question_template"],
                name="unique_assignment_question_template",
            )
        ]
        verbose_name = "Assignment Question"

    def __str__(self):
        return (
            f"{self.assignment.title}: "
            f"{self.question_template.topic}"
        )
