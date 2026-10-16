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