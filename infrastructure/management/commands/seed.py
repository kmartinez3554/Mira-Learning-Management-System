from django.core.management.base import BaseCommand

from infrastructure.seeding.run import run_seed


class Command(BaseCommand):
    help = "Seed algebra teachers, course sections, and student rosters."

    def handle(self, *args, **options):
        counts = run_seed()

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data seeded: "
                f"{counts['teachers']} teachers, "
                f"{counts['courses']} sections, "
                f"{counts['students']} students processed, "
                f"{counts['questions']} questions, "
                f"{counts['quizzes']} quizzes, "
                f"{counts['assignments']} statistics assignments, "
                f"{counts['submissions']} assignment submissions, "
                f"{counts['quiz_attempts']} quiz attempts processed."
            )
        )
