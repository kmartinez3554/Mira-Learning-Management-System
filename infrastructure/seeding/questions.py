from django.db import transaction
from django.core.management import call_command

from question_bank.models import QuestionTemplate, TemplateVariation
from infrastructure.models import SeededQuestionTemplate

from .config import SEED_KEY

QUESTION_SEEDS = (
    {
        "key": "true-false-addition",
        "problem_type": QuestionTemplate.ProblemType.TRUE_FALSE,
        "subject": "Mathematics",
        "unit": "Algebra",
        "topic": "Addition",
        "rendered_question": "True or False: 2 + 2 = 4.",
        "correct_answer": {"ans": "True"},
    },
    {
        "key": "true-false-multiplication",
        "problem_type": QuestionTemplate.ProblemType.TRUE_FALSE,
        "subject": "Mathematics",
        "unit": "Algebra",
        "topic": "Multiplication",
        "rendered_question": "True or False: 3 x 3 = 6.",
        "correct_answer": {"ans": "False"},
    },
    {
        "key": "multiple-choice-addition",
        "problem_type": QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
        "subject": "Mathematics",
        "unit": "Algebra",
        "topic": "Addition",
        "rendered_question": "What is 5 + 3?",
        "correct_answer": {"ans": "B"},
    },
    {
        "key": "multiple-choice-division",
        "problem_type": QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
        "subject": "Mathematics",
        "unit": "Algebra",
        "topic": "Divison",
        "rendered_question": "What is 10 / 2?",
        "correct_answer": {"ans": "C"},
    },
    {
        "key": "arithmetic-addition",
        "problem_type": QuestionTemplate.ProblemType.ARITHMETIC,
        "subject": "Mathematics",
        "unit": "Arithmetic",
        "topic": "Addition",
        "rendered_question": "Solve: 7 + 8 = ?",
        "correct_answer": {"value": 15},
    },
    {
        "key": "arithmetic-multiplication",
        "problem_type": QuestionTemplate.ProblemType.ARITHMETIC,
        "subject": "Mathematics",
        "unit": "Arithmetic",
        "topic": "Multiplation",
        "rendered_question": "Solve: 9 * 3 = ?",
        "correct_answer": {"value": 27},
    },
)


@transaction.atomic
def seed_questions():
    call_command('seed_college_algebra')
    templates = []

    for seed in QUESTION_SEEDS:
        seed_key = f"{SEED_KEY}/question/{seed['key']}"

        template_values = {
            "problem_type": seed["problem_type"],
            "subject": seed["subject"],
            "unit": seed["unit"],
            "topic": seed["topic"],
            "formula": {},
            "answer_template": {},
            "difficulty": QuestionTemplate.Difficulty.EASY,
        }

        variation_values = {
            "parameters": {},
            "rendered_question": seed["rendered_question"],
            "correct_answer": seed["correct_answer"],
        }

        record = (
            SeededQuestionTemplate.objects.select_related("question_template")
            .filter(key=seed_key)
            .first()
        )

        if record is None:
            template = QuestionTemplate.objects.filter(**template_values).first()
            if template is None:
                template = QuestionTemplate.objects.create(**template_values)

            SeededQuestionTemplate.objects.create(
                key=seed_key, question_template=template
            )
        else:
            template = record.question_template

        for field, value in template_values.items():
            setattr(template, field, value)
        template.save(update_fields=[*template_values.keys()])

        for duplicate in QuestionTemplate.objects.filter(**template_values).exclude(pk=template.pk):
            if duplicate.quiz_questions.exists() or duplicate.assignment_links.exists():
                continue

            duplicate.delete()

        variation = template.variations.first()

        if variation is None:
            TemplateVariation.objects.create(
                question_template=template, **variation_values
            )
        else:
            for field, value in variation_values.items():
                setattr(variation, field, value)
            variation.save(update_fields=[*variation_values.keys()])

        templates.append(template)

    return templates
