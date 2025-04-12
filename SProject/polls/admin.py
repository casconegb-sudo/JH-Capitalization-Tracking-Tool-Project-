# This file is used to register models to the admin site
# Created by: Giovanni Cascone
# Created: October 2024
from django.contrib import admin

# Register your models here.
from .models import Department, Team, Employee, Account, Project, WorkHours, PTO

admin.site.register(Department)
admin.site.register(Team)
admin.site.register(Employee)
admin.site.register(Account)
admin.site.register(Project)
admin.site.register(WorkHours)
admin.site.register(PTO)