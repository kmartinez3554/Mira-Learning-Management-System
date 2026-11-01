from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from courses.models import Course, Enrollment
from question_bank.models import QuestionTemplate, TemplateVariation
from quizzes.models import Quiz, QuizAttempt, QuizQuestion

User = get_user_model()


class QuizTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.other_teacher = User.objects.create_user(
            email="other@example.com",
            password="testpassword123",
            role=User.Role.TEACHER,
        )
        self.student = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.course = Course.objects.create(name="Algebra 101", section="01", teacher=self.teacher)
        Enrollment.objects.create(course=self.course, student=self.student)

        self.template_mc = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
            subject="Algebra",
            topic="Multiple Choice",
        )
        self.variation_mc = TemplateVariation.objects.create(
            question_template=self.template_mc,
            rendered_question="Which is A?",
            correct_answer={"ans": "A"},
        )

        self.template_tf = QuestionTemplate.objects.create(
            problem_type=QuestionTemplate.ProblemType.TRUE_FALSE,
            subject="Algebra",
            topic="True or False",
        )
        self.variation_tf = TemplateVariation.objects.create(
            question_template=self.template_tf,
            rendered_question="True or false: Is true true?",
            correct_answer={"ans": "True"},
        )

        self.list_url = reverse("quizzes:viewAllQuizzes", args=[self.course.id])
        self.create_url = reverse("quizzes:quiz_create", args=[self.course.id])

    def make_quiz(self, attempts_allowed=1, due_at=None):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Student Quiz",
            status=Quiz.Status.PUBLISHED,
            attempts_allowed=attempts_allowed,
            due_at=due_at,
        )
        self.mc_question = QuizQuestion.objects.create(
            quiz=quiz,
            question_template=self.template_mc,
            template_variation=self.variation_mc,
            points_possible=10,
            position=1,
        )
        self.tf_question = QuizQuestion.objects.create(
            quiz=quiz,
            question_template=self.template_tf,
            template_variation=self.variation_tf,
            points_possible=10,
            position=2,
        )
        return quiz

    def take_url(self, quiz):
        return reverse("quizzes:quiz_take", args=[self.course.id, quiz.id])

    def test_teacher_sees_create_quiz_button(self):
        self.client.force_login(self.teacher)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create Quiz")

    def test_student_does_not_see_create_quiz_button(self):
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'data-bs-target="#new-quiz"')

    def test_teacher_creates_quiz_as_draft(self):
        self.client.force_login(self.teacher)
        data = {
            "title": "Quiz 1",
            "description": "First quiz",
            "weight": 50,
            "attempts_allowed": 2,
            "status": Quiz.Status.DRAFT,
        }
        response = self.client.post(self.create_url, data)
        quiz = Quiz.objects.get(title="Quiz 1")
        self.assertRedirects(response, f"{self.list_url}?created={quiz.id}")
        self.assertEqual(quiz.status, Quiz.Status.DRAFT)
        self.assertEqual(quiz.weight, 50)
        self.assertEqual(quiz.course, self.course)

    def test_student_cannot_see_draft_quiz(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Draft Quiz",
            status=Quiz.Status.DRAFT,
        )
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertNotContains(response, "Draft Quiz")

    def test_student_can_see_published_quiz(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Published Quiz",
            status=Quiz.Status.PUBLISHED,
        )
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, "Published Quiz")

    def test_other_teacher_cannot_create_quiz(self):
        self.client.force_login(self.other_teacher)
        response = self.client.post(self.create_url, {"title": "Quiz", "weight": 10})
        self.assertRedirects(response, reverse("course_list"))
        self.assertFalse(Quiz.objects.filter(title="Quiz").exists())

    def test_quiz_detail_has_add_existing_dropdown_with_types(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Quiz",
            status=Quiz.Status.DRAFT,
        )
        self.client.force_login(self.teacher)
        detail_url = reverse("quizzes:quiz_detail", args=[self.course.id, quiz.id])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add Existing")
        for choice_val, choice_label in QuestionTemplate.ProblemType.choices:
            self.assertContains(response, choice_label)

    def test_add_existing_lists_filtered_templates_and_adds_question(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Quiz for Questions",
            status=Quiz.Status.DRAFT,
        )
        self.client.force_login(self.teacher)
        add_url = reverse("quizzes:quiz_add_existing", args=[self.course.id, quiz.id])

       
        response = self.client.get(f"{add_url}?type=multiple_choice")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Multiple Choice")
        self.assertNotContains(response, "True or False")

       
        post_response = self.client.post(f"{add_url}?type=multiple_choice", {
            "question_template_id": self.template_mc.id,
        })
        detail_url = reverse("quizzes:quiz_detail", args=[self.course.id, quiz.id])
        self.assertRedirects(post_response, detail_url)

        self.assertEqual(quiz.questions.count(), 1)
        q = quiz.questions.first()
        self.assertEqual(q.question_template, self.template_mc)
        self.assertEqual(q.template_variation.rendered_question, "Which is A?")

    def test_student_quiz_list_shows_attempts_left_and_take_link(self):
        quiz = self.make_quiz(attempts_allowed=2)
        self.client.force_login(self.student)
        response = self.client.get(self.list_url)
        self.assertContains(response, "2 attempts left")
        self.assertContains(response, self.take_url(quiz))
        self.assertContains(response, "Start quiz")

    def test_student_can_start_and_resume_quiz(self):
        quiz = self.make_quiz()
        self.client.force_login(self.student)

        response = self.client.post(self.take_url(quiz), {"action": "start"})
        self.assertRedirects(response, self.take_url(quiz))

        attempt = QuizAttempt.objects.get(quiz=quiz, student=self.student)
        self.assertEqual(attempt.attempt_number, 1)
        self.assertEqual(attempt.status, QuizAttempt.Status.IN_PROGRESS)

        response = self.client.get(self.take_url(quiz))
        self.assertContains(response, "Which is A?")
        self.assertContains(response, "True or false: Is true true?")
        self.assertContains(response, f'name="q_{self.mc_question.id}"')
        self.assertContains(response, f'name="q_{self.tf_question.id}"')

    def test_autosave_stores_answers_on_attempt(self):
        quiz = self.make_quiz()
        self.client.force_login(self.student)
        self.client.post(self.take_url(quiz), {"action": "start"})
        attempt = QuizAttempt.objects.get(quiz=quiz, student=self.student)

        save_url = reverse(
            "quizzes:quiz_attempt_save", args=[self.course.id, quiz.id]
        )
        response = self.client.post(save_url, {
            f"q_{self.mc_question.id}": "A",
            f"q_{self.tf_question.id}": "False",
        })
        self.assertJSONEqual(response.content, {"saved": True})

        attempt.refresh_from_db()
        self.assertEqual(attempt.answers[str(self.mc_question.id)], "A")
        self.assertEqual(attempt.answers[str(self.tf_question.id)], "False")

    def test_written_answer_shows_pending_review(self):

        # Create a quiz using the existing test setup
        quiz = self.make_quiz()

        # Change the existing True/False question into a fill-in-the-blank question
        template = self.tf_question.question_template

        template.problem_type = "fill_in_blank"
        template.save(update_fields=["problem_type"])

        # Remove the automatic answer key. Fill-in-the-blank questions must be reviewed by a teacher
        variation = self.tf_question.template_variation

        variation.correct_answer = {}
        variation.save(update_fields=["correct_answer"])

        # Log in as the student
        self.client.force_login(self.student)

        # Start the quiz
        self.client.post(
            self.take_url(quiz),
            {"action": "start"},
        )

        # Submit the quiz. The first question is multiple choice and the second question is a written explanation
        response = self.client.post(
            self.take_url(quiz),
            {
                "action": "submit",
                f"q_{self.mc_question.id}": "A",
                f"q_{self.tf_question.id}": "True is true because it is not false.",
            },
            follow=True,
        )

        # Retrieve the saved quiz attempt
        attempt = QuizAttempt.objects.get(
            quiz=quiz,
            student=self.student,
        )

        # Check that the quiz was submitted
        self.assertEqual(
            attempt.status,
            QuizAttempt.Status.SUBMITTED,
        )

        # Check that teacher review is required
        self.assertEqual(
            attempt.grading_status,
            QuizAttempt.GradingStatus.PENDING,
        )

        # No final score should exist yet
        self.assertIsNone(attempt.score)
        self.assertIsNone(attempt.graded_at)

        # Confirm the student's answer was saved
        self.assertEqual(
            attempt.answers[str(self.tf_question.id)],
            "True is true because it is not false.",
        )

        # Confirm the student sees the pending message
        self.assertContains(
            response,
            "Waiting for review from your teacher",
        )

        # Confirm no final percentage is displayed
        self.assertNotContains(
            response,
            "Percentage:",
        )


    def test_submit_grades_quiz_and_shows_wrong_answers(self):
        quiz = self.make_quiz()
        self.client.force_login(self.student)
        self.client.post(self.take_url(quiz), {"action": "start"})

        response = self.client.post(self.take_url(quiz), {
            "action": "submit",
            f"q_{self.mc_question.id}": "B",
            f"q_{self.tf_question.id}": "True",
        })
        self.assertRedirects(response, f"{self.take_url(quiz)}?submitted=1")

        attempt = QuizAttempt.objects.get(quiz=quiz, student=self.student)
        self.assertEqual(attempt.status, QuizAttempt.Status.SUBMITTED)
        self.assertEqual(attempt.score, Decimal("10"))
        self.assertEqual(attempt.points_possible, Decimal("20"))

        response = self.client.get(f"{self.take_url(quiz)}?submitted=1")
        self.assertContains(response, "Quiz submitted.")
        self.assertContains(response, "10 / 20")
        self.assertContains(response, "Incorrect")
        self.assertContains(response, "Correct answer: A")

    def test_past_due_quiz_auto_submits_saved_answers(self):
        quiz = self.make_quiz(due_at=timezone.now() - timedelta(hours=1))
        attempt = QuizAttempt.objects.create(
            quiz=quiz,
            student=self.student,
            attempt_number=1,
            points_possible=20,
            answers={
                str(self.mc_question.id): "A",
                str(self.tf_question.id): "False",
            },
        )
        self.client.force_login(self.student)

        response = self.client.get(self.take_url(quiz))

        attempt.refresh_from_db()
        self.assertEqual(attempt.status, QuizAttempt.Status.SUBMITTED)
        self.assertEqual(attempt.score, Decimal("10"))
        self.assertContains(response, "Time is up")
        self.assertContains(response, "Your grade")

    def test_attempt_limit_blocks_new_attempts(self):
        quiz = self.make_quiz(attempts_allowed=1)
        self.client.force_login(self.student)
        self.client.post(self.take_url(quiz), {"action": "start"})
        self.client.post(self.take_url(quiz), {
            "action": "submit",
            f"q_{self.mc_question.id}": "A",
        })

        response = self.client.post(self.take_url(quiz), {"action": "start"}, follow=True)

        self.assertEqual(
            QuizAttempt.objects.filter(quiz=quiz, student=self.student).count(), 1
        )
        self.assertContains(response, "You have used all of your attempts.")

    def test_teacher_sees_completed_and_missing_students(self):
        quiz = self.make_quiz(attempts_allowed=2)
        classmate = User.objects.create_user(
            email="classmate@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        Enrollment.objects.create(course=self.course, student=classmate)

        self.client.force_login(self.student)
        self.client.post(self.take_url(quiz), {"action": "start"})
        self.client.post(self.take_url(quiz), {
            "action": "submit",
            f"q_{self.mc_question.id}": "A",
            f"q_{self.tf_question.id}": "True",
        })

        self.client.force_login(self.teacher)
        response = self.client.get(
            reverse("quizzes:quiz_detail", args=[self.course.id, quiz.id])
        )

        self.assertContains(response, "Completion")
        self.assertContains(response, "1 of 2 students completed")
        self.assertContains(response, "Completed")
        self.assertContains(response, "Not completed")
        self.assertContains(response, classmate.email)
        self.assertContains(response, "20 / 20")

    def test_unenrolled_student_cannot_take_quiz(self):
        quiz = self.make_quiz()
        outsider = User.objects.create_user(
            email="outsider@example.com",
            password="testpassword123",
            role=User.Role.STUDENT,
        )
        self.client.force_login(outsider)
        response = self.client.get(self.take_url(quiz))
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

