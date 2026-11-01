
from question_bank.models import TemplateVariation


def generate_arithmetic_answer(parameters):
    a = parameters.get("a")
    b = parameters.get("b")
    operator = parameters.get("operator")

    # For now, accept integer operands.
    if type(a) is not int or type(b) is not int:
        raise ValueError("Arithmetic parameters must be integers.")

    if operator == "+":
        answer = a + b

    elif operator == "-":
        answer = a - b

    elif operator == "*":
        answer = a * b

    else:
        raise ValueError("Unsupported arithmetic operator.")

    return {"value": answer}


def create_arithmetic_variation(template, rendered_question, parameters):
    if template.problem_type != "arithmetic":
        raise ValueError("Template must be an arithmetic question.")

    correct_answer = generate_arithmetic_answer(parameters)

    variation = TemplateVariation.objects.create(
        question_template=template,
        parameters=parameters,
        rendered_question=rendered_question,
        correct_answer=correct_answer,
    )

    return variation
