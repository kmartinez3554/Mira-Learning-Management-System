from django.core.management import get_commands, load_command_class
from django.test import SimpleTestCase


class CommandDiscoveryTests(SimpleTestCase):
    def test_seed_is_discovered_in_infrastructure(self):
        self.assertEqual(get_commands()['seed'], 'infrastructure')
        command = load_command_class('infrastructure', 'seed')
        self.assertEqual(command.__module__, 'infrastructure.management.commands.seed')
