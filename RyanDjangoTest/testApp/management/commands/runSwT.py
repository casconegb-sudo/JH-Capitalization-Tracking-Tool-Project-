# Ryan Medlin
# 10/19/2024
# Runs tests and starts the server

from django.core.management.base import BaseCommand
from django.core.management import call_command

# Defines a custom management command
class Command(BaseCommand):
    help = 'Run tests and then starts the server'

    # Defines the handle method to execute the tests commands
    # Runs the tests
    # Runs the server once all tests are resolved
    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Running tests...'))
        call_command('test')
        self.stdout.write(self.style.SUCCESS('Starting server...'))
        call_command('runserver')