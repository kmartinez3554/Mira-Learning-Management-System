from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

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
        self.assertRedirects(response, "/courses", fetch_redirect_response=False)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)