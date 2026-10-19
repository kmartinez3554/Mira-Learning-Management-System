from django.contrib.auth import get_user_model
from django.db import transaction
from .config import TEACHER_KEYS
from .generate import generate_name
from .users import seed_user

@transaction.atomic
def seed_teachers():
    User = get_user_model()
    teachers = {}

    for key in TEACHER_KEYS:
        first_name, last_name = generate_name(key)

        teacher = seed_user(
            key=key,
            first_name=first_name,
            last_name=last_name,
            role=User.Role.TEACHER
        )

        teachers[key] = teacher

    return teachers