from decimal import Decimal, InvalidOperation

from autograder.grader import grade_quiz


def grade_with_manual_review(quiz, student_answers, manual_grades=None, *, questions=None):
    # Step 1: Grade questions using the existing auto-grader
    result = grade_quiz(quiz, student_answers, questions=questions)

    if manual_grades is None:
        manual_grades = {}

    if not isinstance(manual_grades, dict):
        raise ValueError("Manual grades must be a dictionary.")

    # Step 2: Convert question IDs into strings
    manual_grades = {
        str(question_id): grade
        for question_id, grade in manual_grades.items()
    }

    # Step 3: Look up the points possible for each question
    possible_points = {
        str(question.id): Decimal(question.points_possible)
        for question in (quiz.questions.all() if questions is None else questions)
    }

    # Step 4: Find which questions require manual grading.
    review_ids = {
        str(row["question_id"])
        for row in result["question_results"]
        if row["needs_review"]
    }

    # Prevent teacher grades from overriding automatic questions.
    for question_id in manual_grades:
        if question_id not in review_ids:
            raise ValueError(
                "Manual grades can only be applied to review questions."
            )

    reviewed_points = Decimal("0")

    # Step 5: Process the grading result for each question.
    for row in result["question_results"]:

        row["manual_reviewed"] = False

        if not row["needs_review"]:
            continue

        question_id = str(row["question_id"])

        # No grade yet means this question is still pending.
        if question_id not in manual_grades:
            continue

        raw_grade = manual_grades[question_id]

        # Step 6: Convert the teacher's grade into a number.
        try:
            if isinstance(raw_grade, bool):
                raise ValueError("Invalid teacher grade.")

            points = Decimal(str(raw_grade))

        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Invalid teacher grade.")

        maximum = possible_points[question_id]

        # Step 7: Validate the grade.
        if (
            not points.is_finite()
            or points < 0
            or points > maximum
        ):
            raise ValueError("Teacher grade is outside the allowed range.")

        if points != points.quantize(Decimal("0.01")):
            raise ValueError("Teacher grade has too many decimal places.")

        # Step 8: Record the teacher-awarded points.
        row["points_awarded"] = points
        row["needs_review"] = False
        row["manual_reviewed"] = True

        # Written answers can receive partial credit, so we do not
        # label them simply correct or incorrect.
        row["is_correct"] = None

        reviewed_points += points

    # Step 9: Determine whether any questions remain pending.
    still_pending = any(
        row["needs_review"]
        for row in result["question_results"]
    )

    result["reviewed_points"] = reviewed_points
    result["needs_teacher_review"] = still_pending

    # Step 10: Calculate the final score only when review is complete.
    if still_pending:
        result["score"] = None
        result["grading_status"] = "pending"
    else:
        result["score"] = (
            result["auto_graded_points"] + reviewed_points
        )
        result["grading_status"] = "finalized"

    return result