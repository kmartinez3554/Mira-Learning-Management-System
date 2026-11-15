
from decimal import Decimal, InvalidOperation


def grade_answer(problem_type, correct_answer, student_answer):
    # Convert the student's answer into clean text.
    if student_answer is None:
        student_answer = ""

    student_answer = str(student_answer).strip()

    # The answer key should be a dictionary.
    if not isinstance(correct_answer, dict):
        raise ValueError("The correct answer must be a dictionary.")

    # Multiple choice and true/false use the "ans" key.
    if problem_type in ["multiple_choice", "true_false"]:

        expected = correct_answer.get("ans")

        if expected is None or str(expected).strip() == "":
            raise ValueError("Question is missing a correct answer.")

        # KAN-350: True/false answer keys must be valid.
        if problem_type == "true_false":
            expected_text = str(expected).strip().casefold()

            if expected_text not in ("true", "false"):
                raise ValueError(
                    "True/false answer key must be True or False."
                )

        return (
            student_answer.casefold()
            == str(expected).strip().casefold()
        )

    # Arithmetic questions use the "value" key.
    if problem_type == "arithmetic":

        expected = correct_answer.get("value")

        if expected is None:
            raise ValueError("Arithmetic question has no answer key.")

        try:
            correct_number = Decimal(str(expected))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Invalid arithmetic answer key.")

        if not correct_number.is_finite():
            raise ValueError("Invalid arithmetic answer key.")

        try:
            student_number = Decimal(student_answer)
        except (InvalidOperation, ValueError):
            return False

        return (
            student_number.is_finite()
            and student_number == correct_number
        )

    # Fill-in-the-blank questions require teacher review.
    if problem_type == "fill_in_blank":
        return None

    # An unknown question type indicates a configuration error.
    raise ValueError(f"Unsupported question type: {problem_type}")


def grade_quiz(quiz, student_answers, *, questions=None):
    if questions is None:
        questions = list(
            quiz.questions.select_related(
                "question_template",
                "template_variation",
            ).order_by("position", "id")
        )

    if not questions:
        raise ValueError("Cannot grade a quiz with no questions.")

    total_points = Decimal("0")
    auto_graded_points = Decimal("0")
    needs_teacher_review = False
    question_results = []

    for question in questions:
        # KAN-350: Make sure the variation belongs to this template.
        if (
            question.template_variation.question_template_id
            != question.question_template_id
        ):
            raise ValueError(
                "Question variation belongs to a different template."
            )

        # Get the student's submitted answer.
        # Accept either integer or string question IDs.
        student_answer = student_answers.get(
            question.id,
            student_answers.get(str(question.id), ""),
        )

        problem_type = question.question_template.problem_type

        answer_key = question.template_variation.correct_answer

        # Call our single-question grading function.
        is_correct = grade_answer(
            problem_type,
            answer_key,
            student_answer,
        )

        possible_points = Decimal(question.points_possible)
        total_points += possible_points

        if is_correct is None:
            # Teacher must review this response.
            points_awarded = None
            needs_teacher_review = True

        elif is_correct:
            points_awarded = possible_points
            auto_graded_points += points_awarded

        else:
            points_awarded = Decimal("0")

        # Store this question's result in a dictionary.
        question_results.append({
            "question_id": question.id,
            "is_correct": is_correct,
            "points_awarded": points_awarded,
            "needs_review": is_correct is None,
        })

    # Don't produce a final score until review is complete.
    if needs_teacher_review:
        final_score = None
        grading_status = "pending"
    else:
        final_score = auto_graded_points
        grading_status = "finalized"

    return {
        "score": final_score,
        "auto_graded_points": auto_graded_points,
        "points_possible": total_points,
        "grading_status": grading_status,
        "needs_teacher_review": needs_teacher_review,
        "question_results": question_results,
    }