from django.contrib.auth import get_user_model
from django.test import TransactionTestCase
from django.urls import reverse

from courses.models import Course, Enrollment


class StudentTextbookTests(TransactionTestCase):

    def setUp(self):
        # Temp users for testing
        User = get_user_model()

        self.teacher = User.objects.create(
            email="testteacher@example.com",
            role="teacher",
        )

        self.student = User.objects.create(
            email="teststudent@example.com",
            role="student",
        )

        self.unenrolled_student = User.objects.create(
            email="otherstudent@example.com",
            role="student",
        )

        # 3 temp courses
        self.college = Course.objects.create(
            name="College Algebra",
            teacher=self.teacher,
        )

        self.pre_algebra = Course.objects.create(
            name="Pre-Algebra",
            teacher=self.teacher,
        )

        self.algebra_one = Course.objects.create(
            name="Algebra I",
            teacher=self.teacher,
        )

        # Student 1 enroll in all 3 courses
        Enrollment.objects.create(
            student=self.student,
            course=self.college,
        )

        Enrollment.objects.create(
            student=self.student,
            course=self.pre_algebra,
        )

        Enrollment.objects.create(
            student=self.student,
            course=self.algebra_one,
        )

    # Student 2 no enrollments
    def test_enrolled_student_can_view_textbook_pages(self):
        self.client.force_login(self.student)

        college_url = reverse(
            "student_resources:textbook_page",
            args=[self.college.id],
        )

        pre_algebra_url = reverse(
            "student_resources:textbook_page",
            args=[self.pre_algebra.id],
        )

        self.assertContains(
            self.client.get(college_url),
            "College Algebra Textbook",
        )

        self.assertContains(
            self.client.get(pre_algebra_url),
            "Pre-Algebra Textbook",
        )

    def test_correct_pdf_is_served_for_each_course(self):
        self.client.force_login(self.student)

        college_url = reverse(
            "student_resources:college_algebra_pdf",
            args=[self.college.id],
        )

        pre_algebra_url = reverse(
            "student_resources:college_algebra_pdf",
            args=[self.pre_algebra.id],
        )

        college_response = self.client.get(college_url)
        self.assertEqual(college_response.status_code, 200)
        self.assertEqual(
            college_response["Content-Type"],
            "application/pdf",
        )
        self.assertIn(
            "CollegeAlgebra-OP.pdf",
            college_response["Content-Disposition"],
        )
        college_response.close()

        pre_response = self.client.get(pre_algebra_url)
        self.assertEqual(pre_response.status_code, 200)
        self.assertIn(
            "prealgebra-2e_-_WEB.pdf",
            pre_response["Content-Disposition"],
        )
        pre_response.close()

    def test_enrolled_student_can_download_both_textbooks(self):
        self.client.force_login(self.student)

        books = [
            (self.college, "CollegeAlgebra-OP.pdf"),
            (self.pre_algebra, "prealgebra-2e_-_WEB.pdf"),
        ]

        for course, filename in books:
            url = reverse(
                "student_resources:download_textbook",
                args=[course.id],
            )

            response = self.client.get(url)

            self.assertEqual(response.status_code, 200)
            self.assertIn(
                "attachment",
                response["Content-Disposition"],
            )
            self.assertIn(
                filename,
                response["Content-Disposition"],
            )
            response.close()

    def test_unenrolled_student_cannot_access_textbook(self):
        self.client.force_login(self.unenrolled_student)

        urls = [
            "student_resources:textbook_page",
            "student_resources:college_algebra_pdf",
            "student_resources:download_textbook",
        ]

        for url_name in urls:
            url = reverse(url_name, args=[self.college.id])
            response = self.client.get(url)
            self.assertEqual(response.status_code, 404)

    def test_teacher_cannot_access_student_textbooks(self):
        self.client.force_login(self.teacher)

        urls = [
            "student_resources:textbook_page",
            "student_resources:college_algebra_pdf",
            "student_resources:download_textbook",
        ]

        for url_name in urls:
            url = reverse(url_name, args=[self.college.id])
            response = self.client.get(url)
            self.assertEqual(response.status_code, 404)

    def test_enrolled_student_can_access_algebra_one_textbook(self):
        self.client.force_login(self.student)

        # Check the Algebra I textbook page
        page_url = reverse(
            "student_resources:textbook_page",
            args=[self.algebra_one.id],
        )

        page_response = self.client.get(page_url)
        self.assertContains(
            page_response,
            "Algebra I Textbook",
        )

        # Check the Algebra I PDF viewer
        pdf_url = reverse(
            "student_resources:college_algebra_pdf",
            args=[self.algebra_one.id],
        )

        pdf_response = self.client.get(pdf_url)
        self.assertEqual(pdf_response.status_code, 200)
        self.assertEqual(
            pdf_response["Content-Type"],
            "application/pdf",
        )
        self.assertIn(
            "algebra-1_-_WEB.pdf",
            pdf_response["Content-Disposition"],
        )
        pdf_response.close()

        # Check the Algebra I download
        download_url = reverse(
            "student_resources:download_textbook",
            args=[self.algebra_one.id],
        )

        download_response = self.client.get(download_url)
        self.assertEqual(download_response.status_code, 200)
        self.assertIn(
            "attachment",
            download_response["Content-Disposition"],
        )
        self.assertIn(
            "algebra-1_-_WEB.pdf",
            download_response["Content-Disposition"],
        )
        download_response.close()

    def test_archived_algebra_one_textbook_is_not_accessible(self):
        # Create an archived Algebra I course
        archived_course = Course.objects.create(
            name="Algebra I",
            section="Archived",
            is_active=False,
            teacher=self.teacher,
        )

        # Enroll the student in the archived course
        Enrollment.objects.create(
            student=self.student,
            course=archived_course,
        )

        # Log in as the enrolled student
        self.client.force_login(self.student)

        # Check the textbook page, PDF viewer, and download
        urls = [
            "student_resources:textbook_page",
            "student_resources:college_algebra_pdf",
            "student_resources:download_textbook",
        ]

        for url_name in urls:
            url = reverse(
                url_name,
                args=[archived_course.id],
            )

            response = self.client.get(url)

            # Archived courses must deny textbook access
            self.assertEqual(response.status_code, 404)
