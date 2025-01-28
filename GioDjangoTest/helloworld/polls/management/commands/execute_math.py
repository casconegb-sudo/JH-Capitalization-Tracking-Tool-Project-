from django.core.management.base import BaseCommand
from django.db import connection

class Command(BaseCommand):
    help = 'Execute the SQL queries from math.sql'

    def handle(self, *args, **kwargs):
        sql_file_path = 'math.sql'  # Update this path to the correct location of your math.sql file
        with open(sql_file_path, 'r') as file:
            sql_queries = file.read()

        with connection.cursor() as cursor:
            cursor.execute(sql_queries)

        self.stdout.write(self.style.SUCCESS('Successfully executed math.sql'))