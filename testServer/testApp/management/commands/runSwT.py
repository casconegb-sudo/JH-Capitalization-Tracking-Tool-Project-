from django.core.management.base import BaseCommand
from django.core.management import call_command

class Command(BaseCommand):
    help = 'Run tests and then starts the server'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Running tests...'))
        call_command('test')
        self.stdout.write(self.style.SUCCESS('Starting server...'))
        call_command('runserver')