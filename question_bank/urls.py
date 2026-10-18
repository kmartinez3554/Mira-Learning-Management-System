from django.urls import path
from . import views

app_name = "question_bank"

urlpatterns = [
    path(
        "<int:course_id>/question-bank/",
        views.question_bank,
        name="list"
    ),

    path(
        "<int:course_id>/question-bank/create-assignment/",
        views.create_assignment,
        name="create_assignment",
    ),
    
]