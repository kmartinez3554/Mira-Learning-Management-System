from django.db import models
from django.conf import settings


class Assignment(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'
        CLOSED = 'closed', 'Closed'

    course = models.ForeignKey(
        'courses.Course',
        on_delete=models.CASCADE,
        related_name='assignments',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    points_possible = models.PositiveIntegerField(default=100)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('due_at', 'title')

    def __str__(self):
        return f'{self.course}: {self.title}'

""" Submissions model created to track if an assignment has been submitted or not """
class Submission(models.Model):
    assignment = models.ForeignKey(
        Assignment,
        on_delete = models.CASCADE,
        related_name = 'submissions'
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete = models.CASCADE,
        related_name = 'submissions',
        limit_choices_to = {'role': 'student'}
    )

    submitted_at = models.DateTimeField(
        auto_now_add = True
    )

    score = models.PositiveIntegerField(
        null = True,
        blank = True
    )

    graded_at = models.DateTimeField(
        null = True,
        blank = True
    )

    class Meta:
        ordering = ('-submitted_at',)
        constraints = [
            models.UniqueConstraint(
                fields = ['assignment', 'student'],
                name = 'unique_assignment_student_submission'
            )
        ]

    def __str__(self):
        return f'{self.student} - {self.assignment.title}'