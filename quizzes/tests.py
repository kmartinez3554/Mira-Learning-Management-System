from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags

from courses.models import Course, Enrollment
from question_bank.models import QuestionTemplate, TemplateVariation
from quizzes.models import Quiz, QuizAttempt, QuizQuestion, QuizQuestionTiming
from quizzes.services import calculate_course_quiz_statistics, calculate_question_time_stats, finalize_attempt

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

    def question_url(self, quiz, question):
        return reverse(
            "quizzes:quiz_question",
            args=[self.course.id, quiz.id, question.id],
        )

    def start_attempt(self, quiz):
        self.client.force_login(self.student)
        self.client.post(self.take_url(quiz), {"action": "start"})
        return QuizAttempt.objects.get(quiz=quiz, student=self.student)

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
        self.assertRedirects(post_response, f"{add_url}?type=multiple_choice")

        self.assertEqual(quiz.questions.count(), 1)
        q = quiz.questions.first()
        self.assertEqual(q.question_template, self.template_mc)
        self.assertEqual(q.template_variation.rendered_question, "Which is A?")

    def test_add_existing_does_not_duplicate_questions(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="No Dupes",
            status=Quiz.Status.DRAFT,
        )
        self.client.force_login(self.teacher)
        add_url = reverse("quizzes:quiz_add_existing", args=[self.course.id, quiz.id])
        payload = {"question_template_id": self.template_mc.id}

        self.client.post(f"{add_url}?type=multiple_choice", payload)
        response = self.client.post(
            f"{add_url}?type=multiple_choice", payload, follow=True,
        )

        self.assertEqual(quiz.questions.count(), 1)
        self.assertContains(response, "is already in this quiz")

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
        self.assertRedirects(response, self.take_url(quiz), fetch_redirect_response=False)

        attempt = QuizAttempt.objects.get(quiz=quiz, student=self.student)
        self.assertEqual(attempt.attempt_number, 1)
        self.assertEqual(attempt.status, QuizAttempt.Status.IN_PROGRESS)

        response = self.client.get(self.take_url(quiz))
        question_url = self.question_url(quiz, self.mc_question)
        self.assertRedirects(response, question_url, fetch_redirect_response=False)

        response = self.client.get(question_url)
        self.assertContains(response, "Which is A?")
        self.assertNotContains(response, "True or false: Is true true?")
        self.assertContains(response, f'name="q_{self.mc_question.id}"')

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

        self.assertEqual(len(attempt.question_results), 2)
        self.assertTrue(attempt.question_results[1]['needs_review'])

        stats = calculate_course_quiz_statistics(self.course)[0]
        written_row = next(row for row in stats['questions'] if row['question']['id'] == self.tf_question.pk)
        self.assertEqual(written_row['response_count'], 1)
        self.assertIsNone(written_row['incorrect_percent'])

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
        timing = QuizQuestionTiming.objects.create(
            attempt=attempt, question=self.mc_question,
            opened_at=quiz.due_at - timedelta(seconds=60),
        )
        self.client.force_login(self.student)

        response = self.client.get(self.take_url(quiz))

        attempt.refresh_from_db()
        self.assertEqual(attempt.status, QuizAttempt.Status.SUBMITTED)
        self.assertEqual(attempt.score, Decimal("10"))
        self.assertContains(response, "Time is up")
        self.assertContains(response, "Your grade")
        timing.refresh_from_db()
        self.assertEqual(timing.seconds, 60)
        self.assertIsNone(timing.opened_at)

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

    def test_teacher_can_publish_and_unpublish_quiz(self):
        quiz = Quiz.objects.create(
            course=self.course,
            title="Draft Quiz",
            status=Quiz.Status.DRAFT,
        )
        self.client.force_login(self.teacher)
        publish_url = reverse("quizzes:quiz_publish", args=[self.course.id, quiz.id])
        unpublish_url = reverse("quizzes:quiz_unpublish", args=[self.course.id, quiz.id])
        detail_url = reverse("quizzes:quiz_detail", args=[self.course.id, quiz.id])

        response = self.client.post(publish_url)

        quiz.refresh_from_db()
        self.assertEqual(quiz.status, Quiz.Status.PUBLISHED)
        self.assertRedirects(
            response,
            f"{detail_url}?published=1",
            fetch_redirect_response=False,
        )

        response = self.client.post(unpublish_url)

        quiz.refresh_from_db()
        self.assertEqual(quiz.status, Quiz.Status.DRAFT)
        self.assertRedirects(
            response,
            f"{detail_url}?unpublished=1",
            fetch_redirect_response=False,
        )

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

    def test_question_page_renders_one_question_with_sidebar(self):
        quiz = self.make_quiz()
        self.start_attempt(quiz)

        response = self.client.get(self.question_url(quiz, self.mc_question))

        self.assertContains(response, "Which is A?")
        self.assertNotContains(response, "True or false: Is true true?")
        self.assertContains(response, self.question_url(quiz, self.tf_question))
        self.assertNotContains(response, self.question_url(quiz, self.mc_question))
        self.assertContains(response, 'aria-current="page"')
        self.assertContains(response, 'aria-label="Question 1, not answered"')

    def test_answered_question_is_filled_in_sidebar(self):
        quiz = self.make_quiz()
        self.start_attempt(quiz)
        self.client.post(
            self.question_url(quiz, self.mc_question),
            {"action": "save", f"q_{self.mc_question.id}": "A"},
        )

        response = self.client.get(self.question_url(quiz, self.tf_question))

        self.assertContains(response, 'aria-label="Question 1, answered"')
        self.assertContains(response, 'aria-label="Question 2, not answered"')

    def test_opening_another_question_closes_the_visit(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        self.client.get(self.question_url(quiz, self.mc_question))

        timing = QuizQuestionTiming.objects.get(attempt=attempt, question=self.mc_question)
        timing.opened_at = timezone.now() - timedelta(seconds=90)
        timing.save(update_fields=["opened_at"])

        self.client.get(self.question_url(quiz, self.tf_question))

        timing.refresh_from_db()
        self.assertIsNone(timing.opened_at)
        self.assertGreaterEqual(timing.seconds, 90)
        self.assertLessEqual(timing.seconds, 600)

        other = QuizQuestionTiming.objects.get(attempt=attempt, question=self.tf_question)
        self.assertIsNotNone(other.opened_at)
        self.assertEqual(other.visit_count, 1)

    def test_reopening_a_question_adds_to_its_time(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        self.client.get(self.question_url(quiz, self.mc_question))

        timing = QuizQuestionTiming.objects.get(attempt=attempt, question=self.mc_question)
        timing.opened_at = timezone.now() - timedelta(seconds=30)
        timing.save(update_fields=["opened_at"])

        self.client.get(self.question_url(quiz, self.tf_question))
        self.client.get(self.question_url(quiz, self.mc_question))

        timing.refresh_from_db()
        self.assertGreaterEqual(timing.seconds, 30)
        self.assertEqual(timing.visit_count, 2)

    def test_submitting_freezes_question_time(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        self.client.get(self.question_url(quiz, self.mc_question))

        timing = QuizQuestionTiming.objects.get(attempt=attempt, question=self.mc_question)
        timing.opened_at = timezone.now() - timedelta(seconds=45)
        timing.save(update_fields=["opened_at"])

        self.client.post(
            self.question_url(quiz, self.mc_question),
            {"action": "submit", f"q_{self.mc_question.id}": "A"},
        )

        attempt.refresh_from_db()
        timing.refresh_from_db()
        self.assertEqual(attempt.status, QuizAttempt.Status.SUBMITTED)
        self.assertIsNone(timing.opened_at)
        self.assertGreaterEqual(timing.seconds, 45)

        frozen = timing.seconds
        self.client.get(self.question_url(quiz, self.mc_question))
        timing.refresh_from_db()
        self.assertEqual(timing.seconds, frozen)

        response = self.client.post(
            reverse('quizzes:quiz_attempt_save', args=[self.course.pk, quiz.pk]),
            {'question_id': self.mc_question.pk, f'q_{self.mc_question.pk}': 'B'},
        )
        self.assertEqual(response.status_code, 400)
        attempt.refresh_from_db()
        self.assertEqual(attempt.answers[str(self.mc_question.pk)], 'A')

    def test_save_endpoint_accepts_heartbeat(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        self.client.get(self.question_url(quiz, self.mc_question))

        timing = QuizQuestionTiming.objects.get(attempt=attempt, question=self.mc_question)
        timing.opened_at = timezone.now() - timedelta(seconds=25)
        timing.save(update_fields=["opened_at"])

        response = self.client.post(
            reverse("quizzes:quiz_attempt_save", args=[self.course.id, quiz.id]),
            {"question_id": self.mc_question.id},
        )

        self.assertJSONEqual(response.content, {"saved": True})
        timing.refresh_from_db()
        self.assertGreaterEqual(timing.seconds, 25)
        self.assertIsNotNone(timing.opened_at)

    def test_question_time_stats_are_available_for_the_course(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        QuizQuestionTiming.objects.create(
            attempt=attempt, question=self.mc_question, seconds=60,
        )
        QuizQuestionTiming.objects.create(
            attempt=attempt, question=self.tf_question, seconds=120,
        )
        self.client.post(
            self.take_url(quiz),
            {"action": "submit", f"q_{self.mc_question.id}": "A"},
        )

        stats = {
            row["question_id"]: row
            for row in calculate_question_time_stats(self.course)
        }

        self.assertEqual(stats[self.mc_question.id]["attempts"], 1)
        self.assertEqual(stats[self.mc_question.id]["avg_seconds"], 60)
        self.assertEqual(stats[self.mc_question.id]["median_seconds"], 60)
        self.assertEqual(stats[self.tf_question.id]["median_seconds"], 120)

    def test_timing_statistics_use_first_submissions_with_recorded_time(self):
        quiz = self.make_quiz(attempts_allowed=3)
        second = User.objects.create_user(email='second@example.com', role='student')
        Enrollment.objects.create(course=self.course, student=second)

        # A student's first submission can have an attempt number greater than one.
        for student, number, seconds in (
            (self.student, 2, 60),
            (self.student, 3, 600),
            (second, 1, None),
            (second, 2, 900),
        ):
            attempt = QuizAttempt.objects.create(
                quiz=quiz, student=student, attempt_number=number,
                status=QuizAttempt.Status.SUBMITTED, points_possible=20,
            )
            if seconds is not None:
                QuizQuestionTiming.objects.create(attempt=attempt, question=self.mc_question, seconds=seconds)

        stats = calculate_question_time_stats(self.course)
        self.assertEqual(len(stats), 1)
        self.assertEqual(stats[0]['attempts'], 1)
        self.assertEqual(stats[0]['avg_seconds'], 60)
        self.assertEqual(stats[0]['median_seconds'], 60)
        self.assertEqual(stats[0]['question_text'], 'Which is A?')

        self.client.force_login(self.teacher)
        response = self.client.get(reverse('course_statistics', args=[self.course.pk]), {'quiz': quiz.pk})
        self.assertContains(response, '<strong>01:00</strong>', html=True)
        self.assertContains(response, '<th scope="row">Which is A?</th>', html=True)
        self.assertEqual(response.context['quiz_statistics'][0]['question_time_stats'][0]['attempts'], 1)

    def test_late_heartbeat_does_not_restart_previous_question(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        self.client.get(self.question_url(quiz, self.mc_question))
        self.client.get(self.question_url(quiz, self.tf_question))

        self.client.post(
            reverse('quizzes:quiz_attempt_save', args=[self.course.pk, quiz.pk]),
            {'question_id': self.mc_question.pk, 'action': 'touch'},
        )

        previous = QuizQuestionTiming.objects.get(attempt=attempt, question=self.mc_question)
        current = QuizQuestionTiming.objects.get(attempt=attempt, question=self.tf_question)
        self.assertIsNone(previous.opened_at)
        self.assertIsNotNone(current.opened_at)
        self.assertEqual(attempt.question_timings.filter(opened_at__isnull=False).count(), 1)


    def test_refresh_and_pause_do_not_add_visits(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        self.client.get(self.question_url(quiz, self.mc_question))
        self.client.get(self.question_url(quiz, self.mc_question))

        timing = QuizQuestionTiming.objects.get(
            attempt=attempt, question=self.mc_question,
        )
        self.assertEqual(timing.visit_count, 1)

        timing.opened_at = timezone.now() - timedelta(seconds=30)
        timing.save(update_fields=["opened_at"])

        response = self.client.post(
            reverse("quizzes:quiz_attempt_save", args=[self.course.id, quiz.id]),
            {"question_id": self.mc_question.id, "action": "pause"},
        )
        self.assertJSONEqual(response.content, {"saved": True})

        timing.refresh_from_db()
        self.assertIsNone(timing.opened_at)
        paused_seconds = timing.seconds
        self.assertGreaterEqual(paused_seconds, 30)

        self.client.get(self.question_url(quiz, self.mc_question))

        timing.refresh_from_db()
        self.assertEqual(timing.visit_count, 1)
        self.assertGreaterEqual(timing.seconds, paused_seconds)

    def test_saved_results_survive_question_changes(self):
        quiz = self.make_quiz()
        attempt = self.start_attempt(quiz)
        self.client.post(self.take_url(quiz), {
            'action': 'submit',
            f'q_{self.mc_question.pk}': 'B',
            f'q_{self.tf_question.pk}': 'True',
        })
        attempt.refresh_from_db()
        saved_results = attempt.question_results
        self.assertEqual(attempt.score, 10)

        self.variation_mc.rendered_question = 'Changed question wording'
        self.variation_mc.correct_answer = {'ans': 'B'}
        self.variation_mc.save()
        self.mc_question.points_possible = 50
        self.mc_question.save()
        self.tf_question.delete()

        stats = calculate_course_quiz_statistics(self.course)[0]
        self.assertEqual(len(stats['questions']), 2)
        self.assertEqual(stats['questions'][0]['question']['text'], 'Which is A?')
        self.assertEqual(stats['questions'][0]['question']['points_possible'], 10)
        self.assertEqual(stats['questions'][0]['incorrect'], 1)
        self.assertEqual(stats['results']['mean'], 50)

        response = self.client.get(self.take_url(quiz))
        self.assertContains(response, 'Which is A?')
        self.assertContains(response, 'Correct answer: A')
        self.assertNotContains(response, 'Changed question wording')
        self.client.force_login(self.teacher)
        teacher_result = self.client.get(reverse(
            'quizzes:quiz_attempt_result', args=[self.course.pk, quiz.pk, attempt.pk],
        ))
        self.assertContains(teacher_result, 'Which is A?')
        self.assertContains(teacher_result, 'Multiple Choice')
        self.assertNotContains(teacher_result, 'Changed question wording')
        attempt.refresh_from_db()
        self.assertEqual(attempt.question_results, saved_results)
        self.assertEqual(attempt.score, 10)

    def test_seeding_saves_results_and_preserves_existing_attempts(self):
        from infrastructure.seeding.questions import seed_questions
        from infrastructure.seeding.statistics import seed_statistics

        self.teacher.email = 'kelly.obrien@example.com'
        self.teacher.save(update_fields=['email'])
        second_student = User.objects.create_user(
            email='secondstudent@example.com', role=User.Role.STUDENT,
        )
        Enrollment.objects.create(course=self.course, student=second_student)
        students = [self.student, second_student]
        templates = seed_questions()

        seed_statistics({'demo': self.course}, {'demo': students}, templates)
        assignment = self.course.assignments.get(title='Statistics Demo Assignment')
        saved_due_at = assignment.due_at
        self.assertIsNotNone(saved_due_at)
        attempts = QuizAttempt.objects.filter(quiz__course=self.course)
        self.assertTrue(attempts.exists())
        for attempt in attempts:
            self.assertEqual(len(attempt.question_results), attempt.quiz.questions.count())

        demo_quizzes = self.course.quizzes.filter(title__in=[
            'Linear Equations and Everyday Math', 'Multiplication, Functions, and Exponents',
        ]).order_by('title')
        topics = [set(quiz.questions.values_list('question_template__topic', flat=True)) for quiz in demo_quizzes]
        self.assertNotEqual(topics[0], topics[1])
        for attempt in attempts.filter(student=self.student):
            self.assertEqual(attempt.score, attempt.points_possible)
        self.assertTrue(QuestionTemplate.objects.filter(source_reference__textbook='college_algebra').exists())

        first_attempt = attempts.order_by('pk').first()
        saved_results = first_attempt.question_results
        saved_score = first_attempt.score
        timings = QuizQuestionTiming.objects.filter(attempt__quiz__course=self.course)
        self.assertTrue(timings.exists())
        for question in QuizQuestion.objects.filter(quiz__course=self.course):
            seconds = list(timings.filter(
                question=question, attempt__attempt_number=1,
            ).values_list('seconds', flat=True))
            self.assertEqual(len(seconds), len(set(seconds)))

        timing = timings.first()
        timing.seconds = 123
        timing.save()
        timing_count = timings.count()
        base_quiz = first_attempt.quiz
        base_quiz.title = 'Statistics Demo Quiz'
        base_quiz.save(update_fields=['title'])

        seed_statistics({'demo': self.course}, {'demo': students}, templates)
        first_attempt.refresh_from_db()
        timing.refresh_from_db()
        self.assertEqual(first_attempt.question_results, saved_results)
        self.assertEqual(first_attempt.score, saved_score)
        self.assertEqual(timing.seconds, 123)
        self.assertEqual(timings.count(), timing_count)
        self.assertEqual(first_attempt.quiz.title, 'Addition Basics')
        self.assertEqual(self.course.quizzes.count(), 3)
        assignment.refresh_from_db()
        self.assertEqual(assignment.due_at, saved_due_at)

    def test_statistics_page_shows_participation_counts(self):
        quiz = self.make_quiz()
        QuizAttempt.objects.create(
            quiz=quiz, student=self.student, attempt_number=1,
            status=QuizAttempt.Status.SUBMITTED, points_possible=20,
        )
        second_student = User.objects.create_user(email='second@example.com', role='student')
        Enrollment.objects.create(course=self.course, student=second_student)

        self.client.force_login(self.teacher)
        response = self.client.get(reverse('course_statistics', args=[self.course.pk]))

        page_text = strip_tags(response.content.decode())
        self.assertIn('Submitted: 1', page_text)
        self.assertIn('In progress: 0', page_text)
        self.assertIn('Not started: 1', page_text)
        self.assertIn('Submissions awaiting grading: 1', page_text)

    def test_pending_retake_is_included_in_grading_workload(self):
        quiz = self.make_quiz(attempts_allowed=2)
        QuizAttempt.objects.create(
            quiz=quiz, student=self.student, attempt_number=1,
            status=QuizAttempt.Status.SUBMITTED,
            grading_status=QuizAttempt.GradingStatus.FINALIZED,
            score=10, points_possible=20,
        )
        QuizAttempt.objects.create(
            quiz=quiz, student=self.student, attempt_number=2,
            status=QuizAttempt.Status.SUBMITTED, points_possible=20,
        )

        stats = calculate_course_quiz_statistics(self.course)[0]

        self.assertEqual(stats['submitted_count'], 1)
        self.assertEqual(stats['pending_grading_count'], 1)
        self.assertEqual(stats['results']['mean'], 50)

    def test_class_average_shows_grade_coverage(self):
        from assessments.models import Assignment, Submission

        second_student = User.objects.create_user(email='second@example.com', role='student')
        Enrollment.objects.create(course=self.course, student=second_student)
        assignment = Assignment.objects.create(
            course=self.course, title='Graded work', status=Assignment.Status.PUBLISHED,
            points_possible=100,
        )
        Submission.objects.create(
            assignment=assignment, student=self.student, score=60,
            grading_status=Submission.GradingStatus.FINALIZED,
        )

        quiz = self.make_quiz()
        QuizAttempt.objects.create(
            quiz=quiz, student=second_student, attempt_number=1,
            status=QuizAttempt.Status.SUBMITTED,
            grading_status=QuizAttempt.GradingStatus.FINALIZED,
            score=20, points_possible=20,
        )

        self.client.force_login(self.teacher)
        response = self.client.get(reverse('course_statistics', args=[self.course.pk]))

        self.assertIn('Based on 1 of 2 students with finalized assignment grades.', strip_tags(response.content.decode()))
        self.assertEqual(response.context['class_average'], 60)

    def test_question_percentages_use_first_submissions(self):
        quiz = self.make_quiz(attempts_allowed=2)
        second_student = User.objects.create_user(email='second@example.com', role='student')
        third_student = User.objects.create_user(email='third@example.com', role='student')
        Enrollment.objects.create(course=self.course, student=second_student)
        Enrollment.objects.create(course=self.course, student=third_student)

        for student, answer in [(self.student, 'A'), (second_student, 'B'), (third_student, '')]:
            attempt = QuizAttempt.objects.create(
                quiz=quiz, student=student, attempt_number=1, points_possible=20,
                answers={str(self.mc_question.pk): answer},
            )
            finalize_attempt(attempt)

        retake = QuizAttempt.objects.create(
            quiz=quiz, student=self.student, attempt_number=2, points_possible=20,
            answers={str(self.mc_question.pk): 'B'},
        )
        finalize_attempt(retake)

        stats = calculate_course_quiz_statistics(self.course)[0]
        row = next(row for row in stats['questions'] if row['question']['id'] == self.mc_question.pk)

        self.assertEqual(row['response_count'], 3)
        self.assertEqual((row['correct'], row['incorrect'], row['blank']), (1, 1, 1))
        self.assertEqual((row['correct_percent'], row['incorrect_percent'], row['blank_percent']), (33.3, 33.3, 33.3))

        self.client.force_login(self.teacher)
        response = self.client.get(reverse('course_statistics', args=[self.course.pk]))
        self.assertContains(response, '1 (33.3%)')

    def test_question_analysis_has_an_empty_state(self):
        self.make_quiz()
        self.client.force_login(self.teacher)

        response = self.client.get(reverse('course_statistics', args=[self.course.pk]))

        self.assertContains(response, 'No analyzed responses are available yet.')

    def test_quiz_name_search_filters_choices_and_results(self):
        quiz = self.make_quiz()
        quiz.title = 'Fractions Review'
        quiz.save()
        other = Quiz.objects.create(course=self.course, title='Addition Quiz', status='published')
        self.client.force_login(self.teacher)
        url = reverse('course_statistics', args=[self.course.pk])

        response = self.client.get(url, {'quiz_search': 'REVIEW fractions', 'quiz': other.pk})
        self.assertEqual([choice['id'] for choice in response.context['quiz_choices']], [str(quiz.pk)])
        self.assertEqual([row['quiz'] for row in response.context['quiz_statistics']], [quiz])
        self.assertEqual(response.context['selected_quiz'], '')
        self.assertEqual(response.context['quiz_search'], 'REVIEW fractions')

        response = self.client.get(url, {'quiz_search': 'does not exist'})
        self.assertEqual(response.context['quiz_choices'], [])
        self.assertContains(response, 'No quizzes match the selected filters.')

    def test_availability_limits_quiz_dropdown(self):
        opened = self.make_quiz()
        closed = Quiz.objects.create(course=self.course, title='Closed Quiz', status='closed')
        overdue = Quiz.objects.create(
            course=self.course, title='Past Due Quiz', status='published',
            due_at=timezone.now() - timedelta(days=1),
        )
        self.client.force_login(self.teacher)
        url = reverse('course_statistics', args=[self.course.pk])

        response = self.client.get(url, {'quiz_status': 'ended', 'quiz': opened.pk})
        expected = {str(closed.pk), str(overdue.pk)}
        self.assertEqual({choice['id'] for choice in response.context['quiz_choices']}, expected)
        self.assertEqual({str(row['quiz'].pk) for row in response.context['quiz_statistics']}, expected)
        self.assertEqual(response.context['selected_quiz'], '')

        response = self.client.get(url, {'quiz_status': 'open', 'quiz': opened.pk})
        self.assertEqual([choice['id'] for choice in response.context['quiz_choices']], [str(opened.pk)])
        self.assertEqual(response.context['selected_quiz'], str(opened.pk))

    def test_statistics_shows_missing_work_and_course_wide_below_target_students(self):
        from assessments.models import Assignment, Submission

        graded = Assignment.objects.create(
            course=self.course, title='Graded work', status='published', points_possible=100,
        )
        due_at = timezone.now() + timedelta(days=2)
        missing = Assignment.objects.create(
            course=self.course, title='Missing dated assignment', status='published', due_at=due_at,
        )
        undated = Assignment.objects.create(course=self.course, title='Undated work', status='published')
        Assignment.objects.create(course=self.course, title='Draft work', status='draft')
        Submission.objects.create(assignment=graded, student=self.student, score=60, grading_status='finalized')
        self.client.force_login(self.teacher)

        response = self.client.get(reverse('course_statistics', args=[self.course.pk]))

        rows = response.context['missing_assignments']
        self.assertEqual({row['assignment'].pk for row in rows}, {missing.pk, undated.pk})
        self.assertTrue(all(row['student'] == self.student for row in rows))
        self.assertEqual(response.context['incomplete_assignment_count'], 2)
        self.assertEqual(response.context['below_target_students'][0]['grade'], 60)
        self.assertContains(response, 'Missing dated assignment')
        assignment_url = reverse('assignment_submissions', args=[self.course.pk, missing.pk])
        self.assertContains(response, f'<a href="{assignment_url}">Missing dated assignment</a>', html=True)
        self.assertEqual(self.client.get(assignment_url).status_code, 200)
        self.assertContains(response, 'No due date')
        self.assertContains(response, 'data-section-toggle', count=2)
        self.assertNotContains(response, 'statistics-assignment-picker')

        page = strip_tags(response.content.decode())
        self.assertLess(page.index('Grade band'), page.index('Students Below 70%'))
        self.assertLess(page.index('Students Below 70%'), page.index('Assignment Statistics'))

        dashboard = self.client.get(reverse('course_detail', args=[self.course.pk]))
        self.assertEqual(len(dashboard.context['missing_assignments']), 2)
        self.assertContains(dashboard, 'Missing dated assignment')
        self.assertContains(dashboard, 'Students Below 70%')
        self.assertNotContains(dashboard, 'No students have incomplete assignments.')
