from django.contrib.auth import get_user_model
from django.db import transaction

from infrastructure.models import SeededUser

from .config import PASSWORD
from .emails import create_email

@transaction.atomic
def seed_user(key, first_name, last_name, role):
    record = (
        SeededUser.objects.select_related("user")
        .filter(key=key)
        .first()
    )

    User = get_user_model()

    seeded_user = record.user if record else None

    # exclude this account when we create email from emails.py:create_email()
    other_users = User.objects.all()
    if seeded_user:
        other_users = other_users.exclude(pk=seeded_user.pk) 

    used_emails = {
        email.casefold()
        for email in other_users.values_list("email", flat=True)
    }

    email = create_email(first_name, last_name, used_emails)
    if seeded_user is None: # Create the user only if it hasn't been created before.
        seeded_user = User.objects.create_user(
            email=email,
            password=PASSWORD,
            first_name=first_name,
            last_name=last_name,
            role=role
        )

        SeededUser.objects.create(key=key, user=seeded_user)
    else: # update an existing user mapped to this key
        seeded_user.email = email
        seeded_user.first_name = first_name
        seeded_user.last_name = last_name

        if not seeded_user.check_password(PASSWORD):
            seeded_user.set_password(PASSWORD)

        seeded_user.save(update_fields= ["email", "first_name", "last_name", "password"])

    return seeded_user

