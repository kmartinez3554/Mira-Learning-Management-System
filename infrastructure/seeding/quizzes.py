from django.db import transaction
from django.contrib.auth import get_user_model

from quizzes.models import Quiz, QuizQuestion
from courses.models import Course


@transaction.atomic
def seed_premade_quizzes(templates):
    User = get_user_model()
    teachers = User.objects.filter(role="teacher").filter(
        email__in=["mark.bailey@example.com", "kelly.obrein@example.com"]
    )
    for teacher in teachers:
        course = Course.objects.filter(teacher=teacher).first()
        if not course:
            continue
        quiz = Quiz.objects.create(
            course=course,
            title="Premade Quiz",
            description="Premade quiz with all example question types",
            weight=100,
            attempts_allowed=1,
            status=Quiz.Status.PUBLISHED,
            is_published=True,
        )
        for idx, template in enumerate(templates):
            variation = template.variations.first()
            if variation:
                QuizQuestion.objects.create(
                    quiz=quiz,
                    question_template=template,
                    template_variation=variation,
                    points_possible=10,
                    position=idx + 1,
                )
    return teachers
