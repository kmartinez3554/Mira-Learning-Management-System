from django.urls import path

from . import views

app_name = "student_resources"

urlpatterns = [
    # Show the textbook page for a specific course
    path(
        "<int:course_id>/",
        views.textbook_page,
        name="textbook_page",
    ),

    # Display the PDF for that course
    path(
        "<int:course_id>/college-algebra/pdf/",
        views.college_algebra_pdf,
        name="college_algebra_pdf",
    ),

    # Download the textbook assigned to this course.
    path(
        "<int:course_id>/download/",
        views.download_textbook,
        name="download_textbook",
    ),
]
