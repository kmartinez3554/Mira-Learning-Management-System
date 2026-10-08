from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from assessments.models import Assignment
from courses.models import Course, Enrollment

# This basically creates:'
# - 8 students
# - 3 teachers
# - 4 sections of Algebra I, one inactive: A, B, C and archived
# - Enrollments for the students 
# - 6 assignments. 3 in A and 3 in B
class Command(BaseCommand):
    help = 'Create Algebra I sample data.'

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        teachers, students = [], []
        for role, count, users in [('teacher', 3, teachers), ('student', 8, students)]: # creating 3 teachers and 8 students. 
            for number in range(1, count + 1):
                user, created = User.objects.get_or_create(
                    email=f'{role}{number}@example.com',
                    defaults={'role': role, 'first_name': role.title(), 'last_name': str(number)},
                )
                if created or user.check_password(f'Password{number}'):
                    user.set_password(f'{role.title()}{number}')
                    user.save(update_fields=['password'])
                users.append(user)

        courses = []
        for section, teacher, active in [ # four sections of algebra, one is archived and is set to not active.
            ('A', teachers[0], True), ('B', teachers[0], True),
            ('C', teachers[1], True), ('Archived', teachers[1], False),
        ]:
            course, _ = Course.objects.get_or_create(
                name='Algebra I', section=section, teacher=teacher,
                defaults={'is_active': active},
            )
            courses.append(course)

        for index, student in enumerate(students[:7]):
            Enrollment.objects.get_or_create(course=courses[index % 2], student=student)
        for student in students[:3]:
            Enrollment.objects.get_or_create(course=courses[2], student=student)

        now = timezone.now()
        examples = [
            ('Variables and Expressions', 'draft', None),
            ('One-Step Equations', 'published', now + timedelta(days=7)),
            ('Two-Step Equations', 'published', now - timedelta(days=2)),
            ('Linear Equations Review', 'closed', now - timedelta(days=7)),
            ('Inequalities Practice', 'published', None),
            ('Graphing Linear Functions', 'draft', now + timedelta(days=14)),
        ]
        for index, (title, status, due_at) in enumerate(examples):
            Assignment.objects.get_or_create(
                course=courses[index % 2], title=title,
                defaults={'status': status, 'due_at': due_at},
            )
        self.stdout.write(self.style.SUCCESS(
            'Demo data ready: 3 teachers, 8 students, 4 Algebra I sections, '
            '10 enrollments, 6 assignments. Existing records preserved.'
        ))
