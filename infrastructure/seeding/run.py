from django.db import transaction
from question_bank.models import QuestionTemplate
from .teachers import seed_teachers
from .courses import seed_courses
from .students import seed_students
from .admin import seed_admin
from .questions import seed_questions
from .quizzes import seed_premade_quizzes
from .statistics import seed_statistics


@transaction.atomic
def run_seed():
    teachers = seed_teachers()
    courses = seed_courses(teachers)
    rosters = seed_students(courses)
    admin = seed_admin()
    questions = seed_questions()
    premade_quizzes = seed_premade_quizzes(questions)
    statistics = seed_statistics(courses, rosters, questions)

    return {
        **statistics,
        "teachers": len(teachers),
        "courses": len(courses),
        "students": sum(
            len(students) for students in rosters.values()
        ),
        "questions": len(questions) + statistics["questions"] + QuestionTemplate.objects.filter(
            source_reference__textbook='college_algebra',
        ).count(),
        "quizzes": len(premade_quizzes) + statistics["quizzes"],
    }
