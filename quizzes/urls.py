from django.urls import path
from . import views

app_name = "quizzes"

urlpatterns = [
    path(
        "<int:course_id>/quizzes/",
        views.view_all_quizzes,
        name="viewAllQuizzes"
    ),
]