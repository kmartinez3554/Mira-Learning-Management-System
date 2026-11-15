import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("quizzes", "0006_quizattempt_manual_grades"),
    ]

    operations = [
        migrations.CreateModel(
            name="QuizQuestionTiming",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("seconds", models.PositiveIntegerField(default=0)),
                ("opened_at", models.DateTimeField(blank=True, null=True)),
                ("first_opened_at", models.DateTimeField(blank=True, null=True)),
                ("visit_count", models.PositiveIntegerField(default=0)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "attempt",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="question_timings",
                        to="quizzes.quizattempt",
                    ),
                ),
                (
                    "question",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="timings",
                        to="quizzes.quizquestion",
                    ),
                ),
            ],
            options={
                "verbose_name": "Quiz Question Timing",
                "verbose_name_plural": "Quiz Question Timings",
                "constraints": [
                    models.UniqueConstraint(
                        fields=("attempt", "question"),
                        name="unique_attempt_question_timing",
                    ),
                ],
            },
        ),
    ]
