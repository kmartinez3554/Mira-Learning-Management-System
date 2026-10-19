from django.db import transaction
from courses.models import Course
from infrastructure.models import SeededCourse
from .config import SEED_KEY, SECTIONS

@transaction.atomic
def seed_courses(teachers):
    courses = {}

    for section in SECTIONS:
        section_key = section["key"]
        seed_key = f"{SEED_KEY}/course/{section_key}"

        teacher = teachers[section["teacher_key"]]

        record = ( # inspect existing course record if there is one
            SeededCourse.objects.select_related("course")
            .filter(key=seed_key)
            .first()
        )

        course_values = {
            "name": section["name"],
            "course_code": section["course_code"],
            "section": section["section"],
            "teacher": teacher,
            "is_active": True
        }

        if record is None: # create course
            course = Course.objects.create(**course_values) # unpack and create course from course_values

            SeededCourse.objects.create(key=seed_key, course=course)
        else: # a course already exists with the seed key, update it instead.
            course = record.course

            for field, value in course_values.items():
                setattr(course, field, value)

            course.save(update_fields=[*course_values.keys(), "updated_at"])

        courses[section_key] = course

    return courses
        