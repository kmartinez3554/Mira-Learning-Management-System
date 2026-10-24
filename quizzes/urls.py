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
        "<int:course_id>/quizzes/<int:quiz_id>/add-existing/",
        views.quiz_add_existing,
        name="quiz_add_existing"
    ),
]