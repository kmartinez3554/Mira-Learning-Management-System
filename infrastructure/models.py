from django.db import models
from django.conf import settings

class SeededUser(models.Model): # Represents that a user has been seeded, if not we create one
    key = models.CharField(unique=True)

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seed_record"
    )

    def __str__(self):
        return self.key

    class Meta:
         verbose_name = "Seeded User"

class SeededCourse(models.Model):
    key = models.CharField(unique=True)

    course = models.OneToOneField(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="seed_record"
    )

    class Meta:
         verbose_name = "Seeded Course"
         
    def __str__(self):
            return self.key

class SeededQuiz(models.Model):
    key = models.CharField(unique=True)

    quiz = models.OneToOneField(
        "quizzes.Quiz",
        on_delete=models.CASCADE,
        related_name="seed_record"
    )

    class Meta:
         verbose_name = "Seeded Quiz"

    def __str__(self):
        return self.key

class SeededQuestion(models.Model):
    key = models.CharField(unique=True)

    quiz_question = models.OneToOneField(
        "quizzes.QuizQuestion",
        on_delete=models.CASCADE,
        related_name="seed_record"
    )

    class Meta:
         verbose_name = "Seeded Question"

    def __str__(self):
        return self.key

class SeededQuestionTemplate(models.Model):
    key = models.CharField(unique=True)

    question_template = models.OneToOneField(
        "question_bank.QuestionTemplate",
        on_delete=models.CASCADE,
        related_name="seed_record"
    )

    class Meta:
         verbose_name = "Seeded Question Template"

    def __str__(self):
        return self.key