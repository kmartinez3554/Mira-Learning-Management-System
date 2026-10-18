from django.db import transaction
from .teachers import seed_teachers
from .courses import seed_courses
from .students import seed_students
from .admin import seed_admin

@transaction.atomic
def run_seed():
    teachers = seed_teachers()
    courses = seed_courses(teachers)
    rosters = seed_students(courses)
    admin = seed_admin()

    return {
        "teachers": len(teachers),
        "courses": len(courses),
        "students": sum(
            len(students) for students in rosters.values()
        ),
    }