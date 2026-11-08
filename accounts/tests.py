from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import FieldDoesNotExist


User = get_user_model()


class UniqueAccountTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="student9@example.com",
            password="Student9",
            role=User.Role.STUDENT,
        )

    def test_email_is_normalized_on_create(self):
        user = User.objects.create_user(email="  Teacher9@Example.COM ", password="Teacher9")
        self.assertEqual(user.email, "teacher9@example.com")

    def test_duplicate_email_rejected(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(email="student9@example.com", password="Other123")

    def test_duplicate_email_different_case_rejected(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(email="Student9@EXAMPLE.com", password="Other123")

    def test_case_insensitive_constraint_without_manager(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create(email="STUDENT9@example.com")

    def test_full_clean_rejects_case_duplicate(self):
        duplicate = User(email="Student9@Example.com")
        duplicate.set_password("Other123")
        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_login_accepts_email_in_any_case(self):
        response = self.client.post(
            reverse("login"),
            {"email": "Student9@Example.com", "password": "Student9"},
        )
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    

class UniqueEmailTests(TestCase):
    def test_email_field_is_unique(self):
        self.assertTrue(User._meta.get_field("email").unique)

    def test_case_insensitive_email_constraint_exists(self):
        names = [c.name for c in User._meta.constraints]
        self.assertIn("accounts_unique_email", names)

    def test_email_is_login_field_and_no_username(self):
        self.assertEqual(User.USERNAME_FIELD, "email")
        with self.assertRaises(FieldDoesNotExist):
            User._meta.get_field("username")

    def test_email_required(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="Student1")

    def test_invalid_email_rejected(self):
        user = User(email="not-an-email")
        user.set_password("Student1")
        with self.assertRaises(ValidationError) as ctx:
            user.full_clean()
        self.assertIn("email", ctx.exception.message_dict)



class BasicInfoTests(TestCase):
    def test_stores_first_last_and_email(self):
        user = User.objects.create_user(
            email="ada@example.com",
            password="Student1",
            first_name="Ada",
            last_name="Lovelace",
        )
        user.refresh_from_db()
        self.assertEqual(user.first_name, "Ada")
        self.assertEqual(user.last_name, "Lovelace")
        self.assertEqual(user.email, "ada@example.com")

    def test_names_can_be_updated(self):
        user = User.objects.create_user(email="ada@example.com", password="Student1")
        user.first_name = "Grace"
        user.last_name = "Hopper"
        user.save()
        user.refresh_from_db()
        self.assertEqual(user.get_full_name(), "Grace Hopper")

    def test_names_optional(self):
        user = User.objects.create_user(email="ada@example.com", password="Student1")
        self.assertEqual(user.first_name, "")
        self.assertEqual(user.last_name, "")

    def test_str_uses_full_name(self):
        user = User.objects.create_user(
            email="ada@example.com",
            password="Student1",
            first_name="Ada",
            last_name="Lovelace",
        )
        self.assertEqual(str(user), "Ada Lovelace")

    def test_str_falls_back_to_email(self):
        user = User.objects.create_user(email="ada@example.com", password="Student1")
        self.assertEqual(str(user), "ada@example.com")



class AccountUpdateTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="student9@example.com",
            password="Student9",
            first_name="Old",
            last_name="Name",
        )
        self.other = User.objects.create_user(email="taken@example.com", password="Taken123")
        self.url = reverse("account")

    def post(self, **overrides):
        data = {"first_name": "Ada", "last_name": "Lovelace", "email": "student9@example.com"}
        data.update(overrides)
        return self.client.post(self.url, data)

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_form_prefilled_with_current_info(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'value="Old"')
        self.assertContains(response, 'value="student9@example.com"')

    def test_update_names(self):
        self.client.force_login(self.user)
        response = self.post()
        self.assertRedirects(response, f"{self.url}?saved=1")
        self.user.refresh_from_db()
        self.assertEqual(self.user.get_full_name(), "Ada Lovelace")

    def test_update_email_is_normalized(self):
        self.client.force_login(self.user)
        self.post(email="  New.Address@Example.COM ")
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "new.address@example.com")

    def test_keeping_own_email_is_allowed(self):
        self.client.force_login(self.user)
        response = self.post(email="STUDENT9@example.com")
        self.assertEqual(response.status_code, 302)

    def test_email_taken_by_another_user_rejected(self):
        self.client.force_login(self.user)
        response = self.post(email="Taken@Example.com")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account with this email already exists.")
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "student9@example.com")

    def test_blank_email_rejected(self):
        self.client.force_login(self.user)
        response = self.post(email="")
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "student9@example.com")

    def test_success_message_shown(self):
        self.client.force_login(self.user)
        response = self.client.get(f"{self.url}?saved=1")
        self.assertContains(response, "Your account information was updated.")


import shutil
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image

TEMP_MEDIA_ROOT = tempfile.mkdtemp()


def make_image(name="pic.png"):
    buffer = BytesIO()
    Image.new("RGB", (10, 10), "blue").save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class ProfilePictureTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user(email="student9@example.com", password="Student9")
        self.url = reverse("account")
        self.client.force_login(self.user)

    def post(self, **extra):
        data = {"first_name": "Ada", "last_name": "Lovelace", "email": "student9@example.com"}
        data.update(extra)
        return self.client.post(self.url, data)

    def test_picture_is_optional(self):
        self.assertFalse(self.user.profile_picture)
        response = self.post()
        self.assertEqual(response.status_code, 302)

    def test_upload_picture(self):
        response = self.post(profile_picture=make_image())
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.profile_picture.name.startswith("profile_pictures/"))

    def test_replace_picture(self):
        self.post(profile_picture=make_image("first.png"))
        self.post(profile_picture=make_image("second.png"))
        self.user.refresh_from_db()
        self.assertIn("second", self.user.profile_picture.name)

    def test_clear_picture(self):
        self.post(profile_picture=make_image())
        self.post(**{"profile_picture-clear": "on"})
        self.user.refresh_from_db()
        self.assertFalse(self.user.profile_picture)

    def test_non_image_rejected(self):
        bad = SimpleUploadedFile("notes.txt", b"not an image", content_type="text/plain")
        response = self.post(profile_picture=bad)
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertFalse(self.user.profile_picture)

    def test_picture_shown_on_account_page(self):
        self.post(profile_picture=make_image())
        response = self.client.get(self.url)
        self.assertContains(response, 'alt="Profile picture"')


class AccountDisplayTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="student9@example.com",
            password="Student9",
            first_name="Ada",
            last_name="Lovelace",
        )
        User.objects.create_user(email="taken@example.com", password="Taken123")
        self.url = reverse("account")

    def test_details_show_name_and_email(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertContains(response, "Account details")
        self.assertContains(response, '<dd id="account-name">Ada Lovelace</dd>', html=True)
        self.assertContains(response, '<dd id="account-email" class="mb-0">student9@example.com</dd>', html=True)

    def test_missing_name_shows_not_set(self):
        user = User.objects.create_user(email="noname@example.com", password="Noname123")
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, '<dd id="account-name">Not set</dd>', html=True)

    def test_details_update_after_save(self):
        self.client.force_login(self.user)
        self.client.post(self.url, {"first_name": "Grace", "last_name": "Hopper", "email": "student9@example.com"})
        response = self.client.get(self.url)
        self.assertContains(response, '<dd id="account-name">Grace Hopper</dd>', html=True)

    def test_failed_update_keeps_saved_details(self):
        self.client.force_login(self.user)
        response = self.client.post(self.url, {"first_name": "Ada", "last_name": "Lovelace", "email": "taken@example.com"})
        self.assertContains(response, "An account with this email already exists.")
        self.assertContains(response, '<dd id="account-email" class="mb-0">student9@example.com</dd>', html=True)

    def test_nav_hides_my_account_when_logged_out(self):
        response = self.client.get(reverse("landing"))
        self.assertNotContains(response, "My Account")


class AccountRoleTests(TestCase):
    def setUp(self):
        self.url = reverse("account")

    def test_student_sees_student_role(self):
        user = User.objects.create_user(email="s@example.com", password="Student1", role=User.Role.STUDENT)
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, "Role")
        self.assertContains(response, '<span class="badge text-bg-primary">Student</span>', html=True)

    def test_teacher_sees_teacher_role(self):
        user = User.objects.create_user(email="t@example.com", password="Teacher1", role=User.Role.TEACHER)
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, '<span class="badge text-bg-primary">Teacher</span>', html=True)

    def test_role_cannot_be_changed_from_account_page(self):
        user = User.objects.create_user(email="s@example.com", password="Student1", role=User.Role.STUDENT)
        self.client.force_login(user)
        self.client.post(self.url, {
            "first_name": "Sam",
            "last_name": "Student",
            "email": "s@example.com",
            "role": User.Role.TEACHER,
        })
        user.refresh_from_db()
        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertEqual(user.first_name, "Sam")

class ResetPasswordTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="teacher9@example.com",
            password="OldSecret123!",
            first_name="Tina",
            role=User.Role.TEACHER,
        )
        self.forgot_url = reverse("forgot_password")

    def reset_url(self, token=None):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        return reverse("reset_password", args=[uid, token or default_token_generator.make_token(self.user)])

    def new_password(self, first="NewSecret987!", second="NewSecret987!"):
        return {"new_password1": first, "new_password2": second}

    def test_forgot_page_has_labeled_email_field(self):
        response = self.client.get(self.forgot_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Account email")
        self.assertContains(response, 'name="email"')

    def test_known_email_sends_link(self):
        response = self.client.post(self.forgot_url, {"email": "teacher9@example.com"})
        self.assertRedirects(response, f"{self.forgot_url}?sent=1")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["teacher9@example.com"])
        self.assertIn("/reset-password/", mail.outbox[0].body)

    def test_email_is_case_insensitive(self):
        self.client.post(self.forgot_url, {"email": "Teacher9@Example.com"})
        self.assertEqual(len(mail.outbox), 1)

    def test_unknown_email_accepted_without_sending(self):
        response = self.client.post(self.forgot_url, {"email": "nobody@example.com"})
        self.assertRedirects(response, f"{self.forgot_url}?sent=1")
        self.assertEqual(len(mail.outbox), 0)

    def test_sent_message_does_not_reveal_account(self):
        response = self.client.get(f"{self.forgot_url}?sent=1")
        self.assertContains(response, "If an account exists for that email")

    def test_invalid_email_rejected(self):
        response = self.client.post(self.forgot_url, {"email": "not-an-email"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    def test_logged_in_user_redirected_from_forgot(self):
        self.client.force_login(self.user)
        response = self.client.get(self.forgot_url)
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_reset_page_shows_labeled_fields(self):
        response = self.client.get(self.reset_url())
        self.assertContains(response, "Account email")
        self.assertContains(response, 'value="teacher9@example.com"')
        self.assertContains(response, "New Password")
        self.assertContains(response, "Confirm Password")
        self.assertContains(response, ">Save<")

    def test_reset_uses_bootstrap(self):
        response = self.client.get(self.reset_url())
        self.assertContains(response, "form-control")
        self.assertContains(response, "btn btn-primary")

    def test_reset_saves_logs_in_and_redirects_to_courses(self):
        response = self.client.post(self.reset_url(), self.new_password())
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewSecret987!"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_login_works_with_new_password(self):
        self.client.post(self.reset_url(), self.new_password())
        self.client.logout()
        response = self.client.post(reverse("login"), {"email": "teacher9@example.com", "password": "NewSecret987!"})
        self.assertRedirects(response, reverse("course_list"), fetch_redirect_response=False)

    def test_mismatched_passwords_rejected(self):
        response = self.client.post(self.reset_url(), self.new_password("NewSecret987!", "Different987!"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("new_password2", response.context["form"].errors)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("OldSecret123!"))

    def test_weak_password_rejected(self):
        response = self.client.post(self.reset_url(), self.new_password("123", "123"))
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("OldSecret123!"))

    def test_bad_token_shows_expired(self):
        response = self.client.post(self.reset_url(token="bad-token"), self.new_password())
        self.assertContains(response, "invalid or has expired")
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("OldSecret123!"))

    def test_bad_uid_shows_expired(self):
        response = self.client.get(reverse("reset_password", args=["bad", "token"]))
        self.assertContains(response, "invalid or has expired")

    def test_link_works_only_once(self):
        url = self.reset_url()
        self.client.post(url, self.new_password())
        self.client.logout()
        response = self.client.get(url)
        self.assertContains(response, "invalid or has expired")

class ResetPasswordNavigationTests(TestCase):
        
    def test_login_page_links_to_forgot_password(self):
        response = self.client.get(reverse("login"))
        self.assertContains(response, f'href="{reverse("forgot_password")}"')

    def test_footer_links_to_mailpit(self):
        response = self.client.get(reverse("login"))
        self.assertContains(response, f'href="{reverse("mail")}"')


class RegistrationTests(TestCase):
    def setUp(self):
        self.url = reverse("register")
        self.password = "SecureTest987!"

    def registration_data(self, **overrides):
        data = {
            "first_name": "Test",
            "last_name": "Student",
            "email": "newstudent@example.com",
            "role": User.Role.STUDENT,
            "password1": self.password,
            "password2": self.password,
        }
        data.update(overrides)
        return data

    def test_registration_page_loads(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create an Account")
        self.assertContains(response, 'name="email"')
        self.assertContains(response, 'name="role"')

    def test_homepage_and_login_have_registration_links(self):
        for page in ("landing", "login"):
            response = self.client.get(reverse(page))
            self.assertContains(
                response,
                f'href="{self.url}"'
            )

    def test_student_registration_creates_account_and_logs_in(self):
        response = self.client.post(
            self.url,
            self.registration_data()
        )

        self.assertRedirects(
            response,
            reverse("course_list"),
            fetch_redirect_response=False,
        )

        user = User.objects.get(email="newstudent@example.com")

        self.assertEqual(user.role, User.Role.STUDENT)
        self.assertEqual(user.first_name, "Test")
        self.assertEqual(user.last_name, "Student")
        self.assertTrue(user.check_password(self.password))
        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            user.pk,
        )

    def test_duplicate_email_rejected(self):
        User.objects.create_user(
            email="newstudent@example.com",
            password=self.password,
        )

        response = self.client.post(
            self.url,
            self.registration_data(email="NEWSTUDENT@example.com")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "An account with this email already exists."
        )
        self.assertEqual(User.objects.count(), 1)

    def test_duplicate_name_same_role_rejected(self):
        User.objects.create_user(
            email="existing@example.com",
            password=self.password,
            first_name="Test",
            last_name="Student",
            role=User.Role.STUDENT,
        )

        response = self.client.post(
            self.url,
            self.registration_data()
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "for the selected role."
        )
        self.assertEqual(User.objects.count(), 1)

    def test_same_name_different_role_allowed(self):
        User.objects.create_user(
            email="teacher@example.com",
            password=self.password,
            first_name="Test",
            last_name="Student",
            role=User.Role.TEACHER,
        )

        response = self.client.post(
            self.url,
            self.registration_data()
        )

        self.assertRedirects(
            response,
            reverse("course_list"),
            fetch_redirect_response=False,
        )
        self.assertEqual(User.objects.count(), 2)

    def test_mismatched_passwords_rejected(self):
        response = self.client.post(
            self.url,
            self.registration_data(password2="Different987!")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "password2",
            response.context["form"].errors,
        )
        self.assertEqual(User.objects.count(), 0)

    def test_missing_required_fields_rejected(self):
        response = self.client.post(
            self.url,
            self.registration_data(first_name="", last_name="")
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "first_name",
            response.context["form"].errors,
        )
        self.assertIn(
            "last_name",
            response.context["form"].errors,
        )
        self.assertEqual(User.objects.count(), 0)

    def test_logged_in_user_redirected(self):
        user = User.objects.create_user(
            email="existing@example.com",
            password=self.password,
        )
        self.client.force_login(user)

        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            reverse("course_list"),
            fetch_redirect_response=False,
        )
  
    def test_grader_registration_redirects_to_courses(self):
        response = self.client.post(
            self.url,
            self.registration_data(
                email="grader@example.com",
                role=User.Role.GRADER,
            ),
        )

        self.assertRedirects(
            response,
            reverse("course_list"),
        )

        user = User.objects.get(email="grader@example.com")
        self.assertEqual(user.role, User.Role.GRADER)

class GraderRegistrationTests(TestCase):

    def test_grader_role_exists(self):
        self.assertIn(
            ('grader', 'Grader'),
            User.Role.choices
        )

    def test_registration_form_displays_grader_option(self):
        response = self.client.get(
            reverse('register')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'value="grader"')

    def test_user_can_register_as_grader(self):
        response = self.client.post(
            reverse('register'),
            {
                'first_name': 'Test',
                'last_name': 'Grader',
                'email': 'grader@example.com',
                'role': 'grader',
                'password1': 'TestPassword123!',
                'password2': 'TestPassword123!',
            }
        )

        self.assertEqual(response.status_code, 302)

        grader = User.objects.get(
            email = 'grader@example.com'
        )

        self.assertEqual(
            grader.role,
            User.Role.GRADER
        )

        self.assertTrue(
            grader.check_password('TestPassword123!')
        )
class MailpitRouteTests(TestCase):
    def test_mail_redirects_to_mailpit(self):
        response = self.client.get(reverse("mail"))
        self.assertRedirects(response, "http://localhost:8025", fetch_redirect_response=False)
class StudentForgotPasswordTests(TestCase):
    def setUp(self):
        self.url = reverse("forgot_password")
        self.student = User.objects.create_user(
            email="kid@example.com",
            password="StudentPass123!",
            role=User.Role.STUDENT,
        )
        User.objects.create_user(
            email="prof@example.com",
            password="TeacherPass123!",
            role=User.Role.TEACHER,
        )
        User.objects.create_user(
            email="grader@example.com",
            password="GraderPass123!",
            role=User.Role.GRADER,
        )

    def test_active_student_told_to_contact_admin(self):
        response = self.client.post(self.url, {"email": "kid@example.com"})
        self.assertRedirects(response, f"{self.url}?student=1")
        self.assertEqual(len(mail.outbox), 0)

    def test_student_email_any_case(self):
        self.client.post(self.url, {"email": "KID@Example.com"})
        self.assertEqual(len(mail.outbox), 0)

    def test_student_message_shown(self):
        response = self.client.get(f"{self.url}?student=1")
        self.assertContains(response, "Please contact your school administrator.")

    def test_teacher_still_gets_link(self):
        response = self.client.post(self.url, {"email": "prof@example.com"})
        self.assertRedirects(response, f"{self.url}?sent=1")
        self.assertEqual(len(mail.outbox), 1)

    def test_grader_still_gets_link(self):
        self.client.post(self.url, {"email": "grader@example.com"})
        self.assertEqual(len(mail.outbox), 1)

    def test_inactive_student_gets_neutral_message(self):
        self.student.is_active = False
        self.student.save()
        response = self.client.post(self.url, {"email": "kid@example.com"})
        self.assertRedirects(response, f"{self.url}?sent=1")
        self.assertEqual(len(mail.outbox), 0)
