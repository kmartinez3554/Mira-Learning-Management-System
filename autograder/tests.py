from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from courses.models import Course
from question_bank.models import QuestionTemplate, TemplateVariation
from quizzes.models import Quiz, QuizQuestion

from autograder.manual_review import grade_with_manual_review
from autograder.grader import grade_answer, grade_quiz

from autograder.answer_keys import (
    generate_arithmetic_answer,
    create_arithmetic_variation,
    create_multiple_choice_arithmetic_variation,
    create_true_false_arithmetic_variation,
)


class AutoGraderTests(SimpleTestCase):

    def test_kan350_multiple_choice_ignores_case_and_spaces(self):
        result = grade_answer(
            "multiple_choice",
            {"ans": "B"},
            " b ",
        )
        self.assertTrue(result)

    def test_kan350_arithmetic_rejects_nonfinite_student_values(self):
        for student_answer in ["NaN", "Infinity", "-Infinity"]:
            with self.subTest(student_answer=student_answer):
                result = grade_answer(
                    "arithmetic", {"value": 15}, student_answer
                )
                self.assertFalse(result)

    def test_kan350_rejects_invalid_true_false_answer_key(self):
        # Expected to fail BEFORE bug fix
        with self.assertRaises(ValueError):
            grade_answer(
                "true_false", {"ans": "Maybe"}, "True"
            )

    def test_correct_multiple_choice_answer(self):
        result = grade_answer(
            "multiple_choice",
            {"ans": "B"},
            "B",
        )
        self.assertTrue(result)

    def test_incorrect_multiple_choice_answer(self):
        result = grade_answer(
            "multiple_choice",
            {"ans": "B"},
            "A",
        )
        self.assertFalse(result)

    def test_true_false_answer(self):
        result = grade_answer(
            "true_false",
            {"ans": "True"},
            "False",
        )
        self.assertFalse(result)

    def test_correct_arithmetic_answer(self):
        result = grade_answer(
            "arithmetic",
            {"value": 15},
            "15",
        )
        self.assertTrue(result)

    def test_equivalent_numeric_answer(self):
        result = grade_answer(
            "arithmetic",
            {"value": 15},
            "15.0",
        )
        self.assertTrue(result)

    def test_incorrect_arithmetic_answer(self):
        result = grade_answer(
            "arithmetic",
            {"value": 15},
            "12",
        )
        self.assertFalse(result)

    def test_written_answer_requires_review(self):
        result = grade_answer(
            "fill_in_blank",
            {},
            "My written explanation",
        )
        self.assertIsNone(result)

    def test_missing_answer_key_raises_error(self):
        with self.assertRaises(ValueError):
            grade_answer(
                "multiple_choice",
                {},
                "B",
            )

    def test_unknown_question_type_raises_error(self):
        with self.assertRaises(ValueError):
            grade_answer(
                "arithmatic",
                {"value": 15},
                "15",
            )

    def test_kan349_arithmetic_handles_negative_subtraction(self):
        answer = generate_arithmetic_answer({
            "a": -4,
            "b": 6,
            "operator": "-",
        })
        self.assertEqual(answer, {"value": -10})

class QuizGradingTests(TestCase):

    def test_kan349_multiple_choice_rejects_duplicate_choices(self):
        template = QuestionTemplate.objects.create(
            problem_type="multiple_choice",
            subject="Mathematics",
            topic="Addition",
        )

        # 5 + 3 = 8, but 8 appears twice
        with self.assertRaises(ValueError):
            create_multiple_choice_arithmetic_variation(
                template=template,
                parameters={"a": 5, "b": 3, "operator": "+"},
                choices=[6, 8, 8, 11],
            )

        # Invalid choices should not create a database record
        self.assertEqual(
            TemplateVariation.objects.filter(
                question_template=template
            ).count(),
            0,
        )

    def test_kan349_true_false_generator_saves_true_answer(self):
        template = QuestionTemplate.objects.create(
            problem_type="true_false",
            subject="Mathematics",
            topic="Multiplication",
        )

        variation = create_true_false_arithmetic_variation(
            template=template,
            parameters={"a": 3, "b": 3, "operator": "*"},
            claimed_answer=9,
        )

        self.assertEqual(variation.correct_answer, {"ans": "True"})
        self.assertTrue(
            grade_answer("true_false", variation.correct_answer, "true")
        )

    def setUp(self):
        User = get_user_model()

        self.teacher = User.objects.create_user(
            email="grader-teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )

        self.course = Course.objects.create(
            name="Algebra 101",
            section="01",
            teacher=self.teacher,
        )

        self.quiz = Quiz.objects.create(
            course=self.course,
            title="Auto-Grader Test Quiz",
            status=Quiz.Status.PUBLISHED,
        )

    def add_question(self, problem_type, correct_answer, points=10):
        template = QuestionTemplate.objects.create(
            problem_type=problem_type,
            subject="Mathematics",
            topic="Auto-Grader Test",
        )

        variation = TemplateVariation.objects.create(
            question_template=template,
            rendered_question="Example test question",
            correct_answer=correct_answer,
        )

        question = QuizQuestion.objects.create(
            quiz=self.quiz,
            question_template=template,
            template_variation=variation,
            points_possible=points,
            position=self.quiz.questions.count() + 1,
        )

        return question

    def test_all_answers_correct(self):
        # Create two questions worth 10 points each
        q1 = self.add_question(
            "multiple_choice", {"ans": "B"}
        )

        q2 = self.add_question(
            "arithmetic", {"value": 15}
        )

        # Simulate student responses
        student_answers = {
            q1.id: "B",
            q2.id: "15",
        }

        result = grade_quiz(self.quiz, student_answers)

        self.assertEqual(result["score"], Decimal("20"))
        self.assertEqual(result["points_possible"], Decimal("20"))
        self.assertEqual(result["grading_status"], "finalized")
        self.assertFalse(result["needs_teacher_review"])

    def test_one_correct_one_incorrect(self):
        q1 = self.add_question(
            "multiple_choice", {"ans": "B"}
        )

        q2 = self.add_question(
            "arithmetic", {"value": 15}
        )

        student_answers = {
            q1.id: "B",
            q2.id: "12",
        }

        result = grade_quiz(self.quiz, student_answers)

        self.assertEqual(result["score"], Decimal("10"))
        self.assertEqual(result["points_possible"], Decimal("20"))
        self.assertEqual(result["grading_status"], "finalized")

    def test_unanswered_question(self):
        q1 = self.add_question(
            "true_false", {"ans": "True"}
        )

        # An empty dictionary means no answer was submitted
        student_answers = {}

        result = grade_quiz(self.quiz, student_answers)

        self.assertEqual(result["score"], Decimal("0"))
        self.assertEqual(result["points_possible"], Decimal("10"))
        self.assertFalse(result["question_results"][0]["is_correct"])

    def test_missing_correct_answer(self):
        q1 = self.add_question(
            "multiple_choice", {}
        )

        student_answers = {
            q1.id: "B",
        }

        # An invalid answer key should raise an error
        with self.assertRaises(ValueError):
            grade_quiz(self.quiz, student_answers)

    def test_empty_quiz_cannot_be_graded(self):
        # The quiz contains no questions
        with self.assertRaises(ValueError):
            grade_quiz(self.quiz, {})


    def test_mixed_quiz_requires_teacher_review(self):
        # Question 1: Arithmetic, worth 10 points
        q1 = self.add_question(
            "arithmetic",
            {"value": 15}
        )

        # Question 2: Written answer, worth 10 points
        q2 = self.add_question(
            "fill_in_blank",
            {}
        )

        # Simulate student responses
        student_answers = {
            q1.id: "15",
            q2.id: "I used addition to find the answer",
        }

        result = grade_quiz(self.quiz, student_answers)

        # The arithmetic question was graded correctly
        self.assertEqual(
            result["auto_graded_points"],
            Decimal("10")
        )

        # The total quiz is worth 20 points
        self.assertEqual(
            result["points_possible"],
            Decimal("20")
        )

        # The quiz cannot have a final score yet
        self.assertIsNone(result["score"])

        # The quiz needs teacher review
        self.assertEqual(result["grading_status"], "pending")
        self.assertTrue(result["needs_teacher_review"])

        # First question was graded automatically
        self.assertEqual(
            result["question_results"][0]["is_correct"],
            True
        )

        # Second question needs manual review.
        self.assertTrue(
            result["question_results"][1]["needs_review"]
        )

        self.assertIsNone(
            result["question_results"][1]["points_awarded"]
        )

    def test_only_manual_questions_are_pending(self):
        q1 = self.add_question(
            "fill_in_blank",
            {}
        )

        student_answers = {
            q1.id: "My written explanation",
        }

        result = grade_quiz(self.quiz, student_answers)

        self.assertIsNone(result["score"])

        self.assertEqual(
            result["auto_graded_points"],
            Decimal("0")
        )

        self.assertEqual(result["grading_status"], "pending")
        self.assertTrue(result["needs_teacher_review"])


    def test_generate_correct_arithmetic_answer(self):
        parameters = {
            "a": 7,
            "b": 8,
            "operator": "+",
        }

        answer = generate_arithmetic_answer(parameters)

        self.assertEqual(answer, {"value": 15})

    def test_generated_answer_is_saved_in_database(self):
        template = QuestionTemplate.objects.create(
            problem_type="arithmetic",
            subject="Mathematics",
            topic="Addition",
        )

        parameters = {
            "a": 7,
            "b": 8,
            "operator": "+",
        }

        variation = create_arithmetic_variation(
            template=template,
            rendered_question="Solve: 7 + 8 = ?",
            parameters=parameters,
        )

        variation.refresh_from_db()

        # Verify the answer was saved
        self.assertEqual(
            variation.correct_answer,
            {"value": 15},
        )

        # Verify the original grader accepts the answer
        self.assertTrue(
            grade_answer(
                "arithmetic",
                variation.correct_answer,
                "15",
            )
        )

    def test_generated_question_is_graded_correctly(self):
        # Create an arithmetic question template
        template = QuestionTemplate.objects.create(
            problem_type="arithmetic",
            subject="Mathematics",
            topic="Addition",
        )

        # Generate and save a question variation
        parameters = {
            "a": 7,
            "b": 8,
            "operator": "+",
        }

        variation = create_arithmetic_variation(
            template=template,
            rendered_question="Solve: 7 + 8 = ?",
            parameters=parameters,
        )

        # Add the generated question to the quiz
        question = QuizQuestion.objects.create(
            quiz=self.quiz,
            question_template=template,
            template_variation=variation,
            points_possible=10,
            position=1,
        )

        # Simulate a student's answer
        student_answers = {
            question.id: "15",
        }

        # Grade the quiz
        result = grade_quiz(self.quiz, student_answers)

        # Verify the generated answer was saved
        variation.refresh_from_db()

        self.assertEqual(
            variation.correct_answer,
            {"value": 15},
        )

        # Verify the student received full points
        self.assertEqual(result["score"], Decimal("10"))
        self.assertEqual(result["points_possible"], Decimal("10"))
        self.assertEqual(result["grading_status"], "finalized")
        self.assertFalse(result["needs_teacher_review"])

    def test_generated_multiple_choice_answer(self):
        template = QuestionTemplate.objects.create(
            problem_type="multiple_choice",
            subject="Mathematics",
            topic="Addition",
        )

        variation = create_multiple_choice_arithmetic_variation(
            template=template,
            parameters={
                "a": 5,
                "b": 3,
                "operator": "+",
            },
            choices=[6, 8, 9, 11],
        )

        variation.refresh_from_db()

        # The correct value is 8, which is choice B
        self.assertEqual(
            variation.correct_answer,
            {"ans": "B"},
        )

        # The visible choices were also stored
        self.assertEqual(
            variation.parameters["choices"][1]["label"],
            "8",
        )

        # The auto-grader recognizes the generated answer
        self.assertTrue(
            grade_answer(
                "multiple_choice",
                variation.correct_answer,
                "B",
            )
        )

    def test_generated_true_false_answer(self):
        template = QuestionTemplate.objects.create(
            problem_type="true_false",
            subject="Mathematics",
            topic="Multiplication",
        )

        variation = create_true_false_arithmetic_variation(
            template=template,
            parameters={
                "a": 3,
                "b": 3,
                "operator": "*",
            },
            claimed_answer=6,
        )

        variation.refresh_from_db()

        # 3 * 3 is 9, not 6
        self.assertEqual(
            variation.correct_answer,
            {"ans": "False"},
        )

        self.assertTrue(
            grade_answer(
                "true_false",
                variation.correct_answer,
                "False",
            )
        )

    def test_multiple_choice_rejects_missing_correct_option(self):
        template = QuestionTemplate.objects.create(
            problem_type="multiple_choice",
            subject="Mathematics",
            topic="Addition",
        )

        # 5 + 3 = 8, but 8 is missing from the choices
        with self.assertRaises(ValueError):
            create_multiple_choice_arithmetic_variation(
                template=template,
                parameters={
                    "a": 5,
                    "b": 3,
                    "operator": "+",
                },
                choices=[6, 7, 9, 11],
            )

    def test_saved_fill_in_blank_question_requires_review(self):
        # Create a fill-in-the-blank question
        question = self.add_question(
            QuestionTemplate.ProblemType.FILL_IN_BLANK,
            {}
        )

        # Check that Django accepts the question type
        question.question_template.full_clean()

        # Simulate a student's written answer
        student_answers = {
            question.id: "I added 5 to 7 and got 12."
        }

        # Run the auto-grader
        result = grade_quiz(self.quiz, student_answers)

        # Verify that the quiz is pending review
        self.assertEqual(
            result["grading_status"],
            "pending"
        )

        self.assertTrue(
            result["needs_teacher_review"]
        )

        # The quiz should not receive a final grade
        self.assertIsNone(result["score"])

        # Verify the individual question is flagged
        question_result = result["question_results"][0]

        self.assertTrue(
            question_result["needs_review"]
        )

        self.assertIsNone(
            question_result["is_correct"]
        )

        self.assertIsNone(
            question_result["points_awarded"]
        )

    def test_true_false_submission_displays_grade(self):
        from decimal import Decimal
        from quizzes.models import QuizAttempt
        from quizzes.views import finalize_attempt, attempt_result

        # Create three True/False questions
        for _ in range(3):
            self.add_question(
                "true_false",
                {"ans": "True"},
                points=10,
            )

        # Simulate a student's answers
        answers = {
            str(question.id): "True"
            for question in self.quiz.questions.all()
        }

        # Create an in-progress quiz attempt
        attempt = QuizAttempt.objects.create(
            quiz=self.quiz,
            student=self.teacher,
            attempt_number=1,
            points_possible=Decimal("30"),
            answers=answers,
        )

        # Submit and automatically grade the quiz
        finalize_attempt(attempt)
        attempt.refresh_from_db()

        # Verify that the grade was saved
        self.assertEqual(
            attempt.grading_status,
            QuizAttempt.GradingStatus.FINALIZED,
        )
        self.assertEqual(attempt.score, Decimal("30"))
        self.assertEqual(attempt.points_possible, Decimal("30"))

        # Verify that the results page receives the grade
        result = attempt_result(attempt)

        self.assertTrue(result["is_finalized"])
        self.assertFalse(result["is_error"])
        self.assertEqual(result["percent"], 100.0)

    def test_kan350_accepts_string_question_ids(self):
        question = self.add_question("arithmetic", {"value": 15})
        result = grade_quiz(self.quiz, {str(question.id): "15"})
        self.assertEqual(result["score"], Decimal("10"))
        self.assertEqual(result["grading_status"], "finalized")

    def test_kan350_rejects_variation_from_different_template(self):
        # Expected to fail BEFORE the bug fix
        question = self.add_question("arithmetic", {"value": 15})

        other_template = QuestionTemplate.objects.create(
            problem_type="arithmetic",
            subject="Mathematics",
            topic="Different question",
        )
        wrong_variation = TemplateVariation.objects.create(
            question_template=other_template,
            rendered_question="Different question text",
            correct_answer={"value": 15},
        )

        # Simulate an incorrect relationship in the quiz database
        question.template_variation = wrong_variation
        question.save(update_fields=["template_variation"])

        with self.assertRaises(ValueError):
            grade_quiz(self.quiz, {question.id: "15"})

    # KAN-351: Tests for grading written-response questions
    def test_manual_review_finalizes_mixed_quiz(self):
        # One question can be graded automatically.
        arithmetic = self.add_question("arithmetic", {"value": 15})

        # The other question requires a teachers grade
        written = self.add_question("fill_in_blank", {})

        student_answers = {
            arithmetic.id: "15",
            written.id: "I added 7 and 8.",
        }

        # The teacher awards 8.50 out of 10 for the written answer
        manual_grades = {written.id: "8.50"}

        result = grade_with_manual_review(
            self.quiz, student_answers, manual_grades
        )

        # 10 automatic points + 8.50 manual points = 18.50
        self.assertEqual(result["auto_graded_points"], Decimal("10"))
        self.assertEqual(result["reviewed_points"], Decimal("8.50"))
        self.assertEqual(result["score"], Decimal("18.50"))
        self.assertEqual(result["points_possible"], Decimal("20"))
        self.assertEqual(result["grading_status"], "finalized")
        self.assertFalse(result["needs_teacher_review"])

        # The written question is now marked as reviewed
        written_result = result["question_results"][1]
        self.assertTrue(written_result["manual_reviewed"])
        self.assertFalse(written_result["needs_review"])
        self.assertEqual(written_result["points_awarded"], Decimal("8.50"))

    def test_manual_review_stays_pending_when_incomplete(self):
        first = self.add_question("fill_in_blank", {})
        second = self.add_question("fill_in_blank", {})

        student_answers = {
            first.id: "My first explanation",
            second.id: "My second explanation",
        }

        # The teacher has graded only the first written question
        result = grade_with_manual_review(
            self.quiz,
            student_answers,
            {first.id: 6},
        )

        self.assertIsNone(result["score"])
        self.assertEqual(result["reviewed_points"], Decimal("6"))
        self.assertEqual(result["grading_status"], "pending")
        self.assertTrue(result["needs_teacher_review"])

        # First question reviewed, second question still pending
        self.assertTrue(result["question_results"][0]["manual_reviewed"])
        self.assertTrue(result["question_results"][1]["needs_review"])

    def test_manual_review_finalizes_all_written_questions(self):
        first = self.add_question("fill_in_blank", {})
        second = self.add_question("fill_in_blank", {})

        student_answers = {
            first.id: "First response",
            second.id: "Second response",
        }

        # This time every written question has received points
        result = grade_with_manual_review(
            self.quiz,
            student_answers,
            {str(first.id): 7, str(second.id): 9},
        )

        self.assertEqual(result["reviewed_points"], Decimal("16"))
        self.assertEqual(result["score"], Decimal("16"))
        self.assertEqual(result["points_possible"], Decimal("20"))
        self.assertEqual(result["grading_status"], "finalized")
        self.assertFalse(result["needs_teacher_review"])

    def test_manual_review_cannot_override_auto_grade(self):
        question = self.add_question("multiple_choice", {"ans": "B"})

        # A teacher cannot replace points for an objective question
        with self.assertRaises(ValueError):
            grade_with_manual_review(
                self.quiz,
                {question.id: "B"},
                {question.id: 5},
            )

    def test_manual_review_rejects_grade_above_maximum(self):
        question = self.add_question("fill_in_blank", {}, points=10)

        # A 10-point question cannot receive 11 points
        with self.assertRaises(ValueError):
            grade_with_manual_review(
                self.quiz,
                {question.id: "Written answer"},
                {question.id: 11},
            )

    def test_manual_review_rejects_negative_grade(self):
        question = self.add_question("fill_in_blank", {}, points=10)

        # A teacher cannot award negative points
        with self.assertRaises(ValueError):
            grade_with_manual_review(
                self.quiz,
                {question.id: "Written answer"},
                {question.id: -1},
            )

    def test_manual_review_rejects_non_numeric_grade(self):
        question = self.add_question("fill_in_blank", {})

        # Grades must be numbers, not descriptive text
        with self.assertRaises(ValueError):
            grade_with_manual_review(
                self.quiz,
                {question.id: "Written answer"},
                {question.id: "great job"},
            )

    def test_manual_review_rejects_too_many_decimal_places(self):
        question = self.add_question("fill_in_blank", {})

        # 8.125 has three decimal places; only two are allowed
        with self.assertRaises(ValueError):
            grade_with_manual_review(
                self.quiz,
                {question.id: "Written answer"},
                {question.id: "8.125"},
            )


    def test_kan340_incorrect_objective_answers_are_flagged(self):
        # Create three questions, each worth 10 points
        mc = self.add_question("multiple_choice", {"ans": "B"})
        tf = self.add_question("true_false", {"ans": "True"})
        arithmetic = self.add_question("arithmetic", {"value": 15})

        # The student answers all three incorrectly
        answers = {
            mc.id: "A",
            tf.id: "False",
            arithmetic.id: "12",
        }

        result = grade_quiz(self.quiz, answers)

        # All questions can be graded automatically
        self.assertEqual(result["grading_status"], "finalized")
        self.assertEqual(result["score"], Decimal("0"))
        self.assertEqual(result["points_possible"], Decimal("30"))

        # Every incorrect answer must receive zero points
        for row in result["question_results"]:
            with self.subTest(question_id=row["question_id"]):
                self.assertIs(row["is_correct"], False)
                self.assertEqual(row["points_awarded"], Decimal("0"))
                self.assertFalse(row["needs_review"])

    def test_kan340_incorrect_answer_remains_flagged_during_review(self):
        # One incorrect multiple-choice answer
        mc = self.add_question("multiple_choice", {"ans": "B"})

        # One written answer that needs teacher review
        written = self.add_question("fill_in_blank", {})

        answers = {
            mc.id: "A",
            written.id: "My explanation",
        }

        result = grade_with_manual_review(self.quiz, answers)

        # No final quiz score until teacher review is complete
        self.assertEqual(result["grading_status"], "pending")
        self.assertIsNone(result["score"])
        self.assertTrue(result["needs_teacher_review"])

        # Find each question's grading result
        rows = {
            row["question_id"]: row
            for row in result["question_results"]
        }

        # Incorrect objective answer is not pending review
        self.assertIs(rows[mc.id]["is_correct"], False)
        self.assertEqual(
            rows[mc.id]["points_awarded"], Decimal("0")
        )
        self.assertFalse(rows[mc.id]["needs_review"])

        # Written answer is still waiting for the teacher
        self.assertIsNone(rows[written.id]["is_correct"])
        self.assertIsNone(rows[written.id]["points_awarded"])
        self.assertTrue(rows[written.id]["needs_review"])
