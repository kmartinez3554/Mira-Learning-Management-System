from django.urls import path
from . import views

app_name = "quizzes"

urlpatterns = [
    path(
        "<int:course_id>/quizzes/",
        views.view_all_quizzes,
        name="viewAllQuizzes"
    ),
    path(
        "<int:course_id>/quizzes/new/",
        views.quiz_create,
        name="quiz_create"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/",
        views.quiz_detail,
        name="quiz_detail"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/edit/",
        views.quiz_edit,
        name="quiz_edit"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/publish/",
        views.quiz_publish,
        name="quiz_publish"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/unpublish/",
        views.quiz_unpublish,
        name="quiz_unpublish"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/delete/",
        views.quiz_delete,
        name="quiz_delete"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/questions/<int:question_id>/delete/",
        views.quiz_question_delete,
        name="quiz_question_delete"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/take/",
        views.quiz_take,
        name="quiz_take"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/take/q/<int:question_id>/",
        views.quiz_question,
        name="quiz_question"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/take/save/",
        views.quiz_attempt_save,
        name="quiz_attempt_save"
    ),
    path(
        "<int:course_id>/quizzes/<int:quiz_id>/add-existing/",
        views.quiz_add_existing,
        name="quiz_add_existing"
    ),
]