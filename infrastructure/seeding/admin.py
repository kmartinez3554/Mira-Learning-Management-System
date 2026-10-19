import os
from django.contrib.auth import get_user_model
from django.core.management.base import CommandError
from django.db import transaction

@transaction.atomic
def seed_admin():

    email = os.getenv("SUPERUSER_EMAIL", "").strip()
    password = os.getenv("SUPERUSER_PASSWORD", "")

    if not email and not password: 
        return None

    if not email or not password:
        raise CommandError(
            "Credentials are not set correctly for SUPERUSER in env"
        )

    User = get_user_model()

    email = User.objects.normalize_email(email)

    existing_admin = User.objects.filter(email__iexact=email).first()

    if existing_admin:
        if not existing_admin.is_staff or not existing_admin.is_superuser:
            raise CommandError(
                "The configured admin email belongs to "
                "an account without superuser privileges."
            )
        return existing_admin

    return User.objects.create_superuser(email=email,password=password)