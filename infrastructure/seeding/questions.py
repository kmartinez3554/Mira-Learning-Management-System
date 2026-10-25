from django.db import transaction

from question_bank.models import QuestionTemplate, TemplateVariation


@transaction.atomic
def seed_questions():
    templates = []

    # True/False questions
    tf1 = QuestionTemplate.objects.create(
        problem_type=QuestionTemplate.ProblemType.TRUE_FALSE,
        subject="Mathematics",
        unit="Algebra",
        topic="Addition",
        formula={},
        answer_template={},
        difficulty="easy",
    )
    TemplateVariation.objects.create(
        question_template=tf1,
        parameters={},
        rendered_question="True or False: 2 + 2 = 4.",
        correct_answer={"ans": "True"},
    )
    templates.append(tf1)

    tf2 = QuestionTemplate.objects.create(
        problem_type=QuestionTemplate.ProblemType.TRUE_FALSE,
        subject="Mathematics",
        unit="Algebra",
        topic="Multiplication",
        formula={},
        answer_template={},
        difficulty="easy",
    )
    TemplateVariation.objects.create(
        question_template=tf2,
        parameters={},
        rendered_question="True or False: 3 x 3 = 6.",
        correct_answer={"ans": "False"},
    )
    templates.append(tf2)

    # Multiple Choice questions
    mc1 = QuestionTemplate.objects.create(
        problem_type=QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
        subject="Mathematics",
        unit="Algebra",
        topic="Addition",
        formula={},
        answer_template={},
        difficulty="easy",
    )
    TemplateVariation.objects.create(
        question_template=mc1,
        parameters={},
        rendered_question="What is 5 + 3?",
        correct_answer={"ans": "B"},
    )
    templates.append(mc1)

    mc2 = QuestionTemplate.objects.create(
        problem_type=QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
        subject="Mathematics",
        unit="Algebra",
        topic="Divison",
        formula={},
        answer_template={},
        difficulty="easy",
    )
    TemplateVariation.objects.create(
        question_template=mc2,
        parameters={},
        rendered_question="What is 10 / 2?",
        correct_answer={"ans": "C"},
    )
    templates.append(mc2)

    # Arithmetic questions
    ar1 = QuestionTemplate.objects.create(
        problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
        subject="Mathematics",
        unit="Arithmetic",
        topic="Addition",
        formula={},
        answer_template={},
        difficulty="easy",
    )
    TemplateVariation.objects.create(
        question_template=ar1,
        parameters={},
        rendered_question="Solve: 7 + 8 = ?",
        correct_answer={"value": 15},
    )
    templates.append(ar1)

    ar2 = QuestionTemplate.objects.create(
        problem_type=QuestionTemplate.ProblemType.ARITHMETIC,
        subject="Mathematics",
        unit="Arithmetic",
        topic="Multiplation",
        formula={},
        answer_template={},
        difficulty="easy",
    )
    TemplateVariation.objects.create(
        question_template=ar2,
        parameters={},
        rendered_question="Solve: 9 * 3 = ?",
        correct_answer={"value": 27},
    )
    templates.append(ar2)

    return templates
