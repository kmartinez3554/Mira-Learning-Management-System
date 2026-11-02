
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


def create_multiple_choice_arithmetic_variation(
    template, parameters, choices
):

    if template.problem_type != "multiple_choice":
        raise ValueError("Template must be multiple choice.")

    # Calculate the correct mathematical answer.
    correct_value = generate_arithmetic_answer(parameters)["value"]

    # Require four different integer answer choices.
    if (
        len(choices) != 4
        or any(type(choice) is not int for choice in choices)
        or len(set(choices)) != 4
    ):
        raise ValueError("Provide four different integer choices.")

    # The correct answer must appear among the choices.
    if correct_value not in choices:
        raise ValueError("Choices must include the correct answer.")

    # Create labels A, B, C, D.
    letters = ["A", "B", "C", "D"]

    formatted_choices = []

    for index, choice in enumerate(choices):
        formatted_choices.append({
            "value": letters[index],
            "label": str(choice),
        })

    # Find the letter corresponding to the correct number.
    correct_index = choices.index(correct_value)
    correct_letter = letters[correct_index]

    a = parameters["a"]
    b = parameters["b"]
    operator = parameters["operator"]

    question_text = f"What is {a} {operator} {b}?"

    # Store both parameters and visible answer choices.
    saved_parameters = {
        **parameters,
        "choices": formatted_choices,
    }

    return TemplateVariation.objects.create(
        question_template=template,
        parameters=saved_parameters,
        rendered_question=question_text,
        correct_answer={"ans": correct_letter},
    )

def create_true_false_arithmetic_variation(
    template, parameters, claimed_answer
):

    if template.problem_type != "true_false":
        raise ValueError("Template must be true/false.")

    if type(claimed_answer) is not int:
        raise ValueError("Claimed answer must be an integer.")

    # Calculate the actual mathematical answer.
    correct_value = generate_arithmetic_answer(parameters)["value"]

    # Compare the mathematical answer to the stated answer.
    if correct_value == claimed_answer:
        answer = "True"
    else:
        answer = "False"

    a = parameters["a"]
    b = parameters["b"]
    operator = parameters["operator"]

    question_text = (
        f"True or False: {a} {operator} {b} = {claimed_answer}."
    )

    saved_parameters = {
        **parameters,
        "claimed_answer": claimed_answer,
    }

    return TemplateVariation.objects.create(
        question_template=template,
        parameters=saved_parameters,
        rendered_question=question_text,
        correct_answer={"ans": answer},
    )

