from django.db import migrations

def split_name(apps, schema_editor):
    Employee = apps.get_model('polls', 'Employee')
    for employee in Employee.objects.all():
        if ' ' in employee.name:
            employee.first_name, employee.last_name = employee.name.split(' ', 1)
        else:
            employee.first_name = employee.name
            employee.last_name = ''
        employee.save()

class Migration(migrations.Migration):

    dependencies = [
        ('polls', '0014_remove_project_account_id_project_account'),
    ]

    operations = [
        migrations.RunPython(split_name),
    ]
