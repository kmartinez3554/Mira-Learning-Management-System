from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command, get_commands, load_command_class
from django.test import SimpleTestCase, TestCase

from assessments.models import Assignment
from courses.models import Course, Enrollment


class CommandDiscoveryTests(SimpleTestCase):
    def test_seed_is_discovered_in_infrastructure(self):
        self.assertEqual(get_commands()['seed'], 'infrastructure')
        command = load_command_class('infrastructure', 'seed')
        self.assertEqual(command.__module__, 'infrastructure.management.commands.seed')


class SeedCommandTests(TestCase):
    def test_seed_preserves_existing_demo_behavior_and_is_repeatable(self):
        User = get_user_model()
        call_command('seed', stdout=StringIO())

        self.assertEqual(User.objects.filter(role=User.Role.TEACHER).count(), 3)
        self.assertEqual(User.objects.filter(role=User.Role.STUDENT).count(), 8)
        self.assertEqual(Course.objects.count(), 4)
        self.assertEqual(Enrollment.objects.count(), 10)
        self.assertEqual(Assignment.objects.count(), 6)
        self.assertTrue(
            User.objects.get(email='student1@example.com').check_password('Student1')
        )

        models = (User, Course, Enrollment, Assignment)
        before = [list(model.objects.order_by('pk').values()) for model in models]
        call_command('seed', stdout=StringIO())
        after = [list(model.objects.order_by('pk').values()) for model in models]
        self.assertEqual(after, before)
