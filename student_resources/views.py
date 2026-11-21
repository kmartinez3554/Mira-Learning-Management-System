from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.views.decorators.clickjacking import xframe_options_sameorigin

from courses.models import Course

# Assign a PDF file to each supported course
TEXTBOOK_FILES = {
    "College Algebra": "CollegeAlgebra-OP.pdf",
    "Pre-Algebra": "prealgebra-2e_-_WEB.pdf",
    "Algebra I": "algebra-1_-_WEB.pdf",
}

def get_student_textbook_course(request, course_id):
    # Only students can access these textbooks
    if request.user.role != "student":
        raise Http404("Access denied.")

    # Find the course and verify that the student is enrolled
    course = get_object_or_404(
        Course,
        id=course_id,
        is_active=True,
        enrollments__student=request.user,
    )

    # Find the textbook assigned to this course
    filename = TEXTBOOK_FILES.get(course.name)

    # Courses without an assigned textbook cannot access this page
    if filename is None:
        raise Http404("No textbook assigned to this course.")

    return course, filename

@login_required
def textbook_page(request, course_id):
    # Check enrollment and find the textbook
    course, filename = get_student_textbook_course(
        request, course_id
    )

    return render(
        request,
        "student_resources/textbook.html",
        {
            "course": course,
            "textbook_title": course.name,
        },
    )

@login_required
@xframe_options_sameorigin
def college_algebra_pdf(request, course_id):
    # Check enrollment and find the correct PDF filename
    course, filename = get_student_textbook_course(
        request, course_id
    )

    pdf_path = settings.BASE_DIR / "source_textbooks" / filename

    if not pdf_path.is_file():
        raise Http404("Textbook not found.")

    return FileResponse(
        pdf_path.open("rb"),
        content_type="application/pdf",
        as_attachment=False,
        filename=filename,
    )

@login_required
def download_textbook(request, course_id):
    # Verify the student is enrolled and find the textbook
    course, filename = get_student_textbook_course(
        request, course_id
    )

    # Find the PDF inside the source_textbooks folder
    pdf_path = settings.BASE_DIR / "source_textbooks" / filename

    # Return a 404 if the PDF cannot be found
    if not pdf_path.is_file():
        raise Http404("Textbook not found.")

    # Tell the browser to download the PDF
    return FileResponse(
        pdf_path.open("rb"),
        content_type="application/pdf",
        as_attachment=True,
        filename=filename,
    )
