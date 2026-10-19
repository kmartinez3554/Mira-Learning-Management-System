from django.db import models
from django.conf import settings
from django.utils import timezone

# Create your models here.

class Quiz(models.Model):
    # TQUIZ-1: 3 (out of 5 planned) Test Types
    class QuizType(models.TextChoices):
        MULTIPLE_CHOICE = "multiple_choice", "Multiple Choice"
        TRUE_FALSE = "true_false", "True/False"
        SHORT_ANSWER = "short_answer", "Short Answer"

    #TQUIZ-2
    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='quizzes',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    quiz_type = models.CharField(
        max_length=20,
        choices=QuizType.choices,
        default=QuizType.TRUE_FALSE,
    )
    due_at = models.DateTimeField(null=True, blank=True)
    weight = models.PositiveIntegerField(
        default=100,
        help_text="Points/weight this quiz holds in the course"
    )
    
    # TQUIZ-3
    attempts_allowed = models.PositiveIntegerField(
        null=True,
        blank=True,
        default=1
    )
    
    is_published = models.BooleanField(default=True)    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ('due_at', 'title')
        verbose_name = "Quiz"
        verbose_name_plural = "Quizzes"
    
    def __str__(self):
        return f'{self.course}: {self.title}'
    
    @property
    def is_past_due(self):
        """Helper to check if the current time has passed the quiz due date."""
        if self.due_at:
            return timezone.now() >= self.due_at
        return False
    

class QuizQuestion(models.Model):
    quiz = models.ForeignKey(
            Quiz,
            on_delete=models.CASCADE,
            related_name='questions',
        )
    question_template = models.ForeignKey(
            'question_bank.QuestionTemplate',
            on_delete=models.CASCADE,
            related_name='quiz_questions',
        )
    template_variation = models.ForeignKey(
            'question_bank.TemplateVariation',
            on_delete=models.CASCADE,
            related_name='quiz_questions',
    )
    points_possible = models.PositiveIntegerField(default=10)
    position = models.PositiveIntegerField(default=1)
    
    class Meta:
        verbose_name = "Quiz Question"
        verbose_name_plural = "Quiz Questions"

class QuizAttempt(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In progress"
        SUBMITTED = "submitted", "Submitted"

    class GradingStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        FINALIZED = "finalized", "Finalized"
        ERROR = "error", "Grading failed"

    quiz = models.ForeignKey(
        "quizzes.Quiz",
        on_delete=models.PROTECT,
        related_name="attempts",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="quiz_attempts",
    )

    attempt_number = models.PositiveIntegerField()

    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.IN_PROGRESS,
    )
    grading_status = models.CharField(
        max_length=12,
        choices=GradingStatus.choices,
        default=GradingStatus.PENDING,
    )

    started_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    graded_at = models.DateTimeField(null=True, blank=True)

    score = models.DecimalField(
        max_digits=7, decimal_places=2, null=True, blank=True,
    )
    points_possible = models.DecimalField(
        max_digits=7, decimal_places=2,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["quiz", "student", "attempt_number"],
                name="unique_student_quiz_attempt_number",
            ),
        ]
        verbose_name = "Quiz Attempt"
        verbose_name_plural = "Quiz Attempts"
    