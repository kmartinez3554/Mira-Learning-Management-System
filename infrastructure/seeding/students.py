from django.contrib.auth import get_user_model
from django.db import transaction
from courses.models import Enrollment
from .config import SEED_KEY, SECTIONS
from .generate import generate_name, section_student_count
from .users import seed_user


@transaction.atomic
def seed_students(courses):
    User = get_user_model()

    rosters = {}

    for section in SECTIONS:
        section_key = section["key"]
        course = courses[section_key]
        student_count = section_student_count(section_key)

        students = []

        for position in range(1, student_count + 1):
            key = f"{SEED_KEY}/{section_key}/student/{position}"

            first_name, last_name = generate_name(key)

            student = seed_user(
                key=key,
                first_name=first_name,
                last_name=last_name,
                role=User.Role.STUDENT
            )

            Enrollment.objects.get_or_create(course=course, student=student)

            students.append(student)

        rosters[section_key] = students

    return rosters