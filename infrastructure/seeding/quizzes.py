from django.db import transaction
from django.contrib.auth import get_user_model

from quizzes.models import Quiz, QuizQuestion
from courses.models import Course
from infrastructure.models import SeededQuiz, SeededQuestion

from .config import SEED_KEY


@transaction.atomic
def seed_premade_quizzes(templates):
    User = get_user_model()
    teachers = User.objects.filter(role="teacher").filter(
        email__in=["mark.bailey@example.com", "kelly.obrein@example.com"]
    )
    quizzes = []

    for teacher in teachers:
        course = Course.objects.filter(teacher=teacher).first()
        if not course:
            continue

        seed_key = f"{SEED_KEY}/quiz/{course.id}"

        record = (
            SeededQuiz.objects.select_related("quiz")
            .filter(key=seed_key)
            .first()
        )

        quiz_values = {
            "course": course,
            "title": "Premade Quiz",
            "description": "Premade quiz with all example question types",
            "weight": 100,
            "attempts_allowed": 1,
            "status": Quiz.Status.PUBLISHED,
        }

        if record is None:
            existing = Quiz.objects.filter(
                course=course, title=quiz_values["title"]
            ).first()
            if existing:
                quiz = existing
                SeededQuiz.objects.create(key=seed_key, quiz=quiz)
            else:
                quiz = Quiz.objects.create(**quiz_values)
                SeededQuiz.objects.create(key=seed_key, quiz=quiz)
        else:
            quiz = record.quiz

        for field, value in quiz_values.items():
            setattr(quiz, field, value)
        quiz.save(update_fields=[*quiz_values.keys()])

        for idx, template in enumerate(templates):
            variation = template.variations.first()
            if not variation:
                continue

            question_seed_key = f"{seed_key}/question/{idx}"

            q_record = (
                SeededQuestion.objects.select_related("quiz_question")
                .filter(key=question_seed_key)
                .first()
            )

            question_values = {
                "quiz": quiz,
                "question_template": template,
                "template_variation": variation,
                "points_possible": 10,
                "position": idx + 1,
            }

            if q_record is None:
                existing_q = QuizQuestion.objects.filter(
                    quiz=quiz, position=question_values["position"]
                ).first()
                if existing_q:
                    question = existing_q
                    SeededQuestion.objects.create(
                        key=question_seed_key, quiz_question=question
                    )
                else:
                    question = QuizQuestion.objects.create(**question_values)
                    SeededQuestion.objects.create(
                        key=question_seed_key, quiz_question=question
                    )
            else:
                question = q_record.quiz_question

            for field, value in question_values.items():
                setattr(question, field, value)
            question.save(update_fields=[*question_values.keys()])

        quizzes.append(quiz)

    return quizzes
