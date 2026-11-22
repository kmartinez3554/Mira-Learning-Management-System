from django.db import models
from django.conf import settings
from django.utils import timezone

# Create your models here.

class Quiz(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'
        CLOSED = 'closed', 'Closed'

    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='quizzes',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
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
    
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ('due_at', 'title')
        verbose_name = "Quiz"
        verbose_name_plural = "Quizzes"
    
    def __str__(self):
        return f'{self.course}: {self.title}'
    
    @property
    def is_past_due(self):
        # Helper to check if the current time has passed the quiz due date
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
    answers = models.JSONField(default=dict, blank=True)

    # Question results are recorded when the attempt is submitted.
    question_results = models.JSONField(null=True, blank=True, default=None)

    # Stores points awarded by the teacher for fill-in-the-blank questions
    manual_grades = models.JSONField(
        default=dict,
        blank=True,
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


class QuizQuestionTiming(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name="question_timings",
    )
    question = models.ForeignKey(
        QuizQuestion,
        on_delete=models.CASCADE,
        related_name="timings",
    )

    seconds = models.PositiveIntegerField(default=0)
    opened_at = models.DateTimeField(null=True, blank=True)
    first_opened_at = models.DateTimeField(null=True, blank=True)
    visit_count = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_attempt_question_timing",
            ),
        ]
        verbose_name = "Quiz Question Timing"
        verbose_name_plural = "Quiz Question Timings"

    def __str__(self):
        return (
            f"{self.attempt.student} - {self.attempt.quiz.title} "
            f"(attempt {self.attempt.attempt_number}) "
            f"question {self.question.position}: {self.seconds}s"
        )
    