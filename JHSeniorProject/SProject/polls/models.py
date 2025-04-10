# Models used in the Django application
# Created by: Giovanni Cascone
# Created: October 2024
# Modified by: Ryan Medlin & Joshua Freeman
# Last Modified: February 2025
# This program stores the models for the Django application. The models are used to create the database tables for the application.

from django.db import models
import random
import uuid

# Create your models here.
from django.db import models

class DisplayValues(models.Model):
    entry_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    jh_id = models.CharField(max_length=6)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    team_name = models.CharField(max_length=100, null=True, blank=True)
    project_name = models.CharField(max_length=100, null=True, blank=True)
    department_name = models.CharField(max_length=100, null=True, blank=True)
    pto_forecast = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    eom_approval = models.BooleanField(default=False)
    hours_forecasted = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    pto_actual = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    actual_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    percent_difference = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    year_month = models.DateField()

class Meta:
    db_table = 'DisplayValues'

class Department(models.Model):
    department_id = models.CharField(db_column='DepartmentID', max_length=36, primary_key=True)
    name = models.CharField(db_column='Name', max_length=100)

    class Meta:
        db_table = 'Department'

    def __str__(self):
        return self.name
    
class Employee(models.Model):
    employee_id = models.CharField(
        db_column='EmployeeID',
        max_length=36,
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    jh_id = models.CharField(
        db_column='JHID',
        max_length=6,
        unique=True,
        editable=False,
        default=''
    )
    first_name = models.CharField(db_column='FirstName', max_length=50, default='')
    last_name = models.CharField(db_column='LastName', max_length=50, default='')
    email = models.EmailField(db_column='Email', max_length=254, unique=True)
    password = models.CharField(db_column='Password', max_length=100)
    department = models.ForeignKey(
        'Department', db_column='DepartmentID', null=True, on_delete=models.SET_NULL
    )
    team = models.ForeignKey(
        'Team', db_column='TeamID', null=True, on_delete=models.SET_NULL, related_name='employees'
    )
    is_manager = models.BooleanField(default=False)

    class Meta:
        db_table = 'Employee'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def save(self, *args, **kwargs):
        if not self.jh_id:
            self.jh_id = self.generate_unique_jh_id()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_unique_jh_id():
        while True:
            jh_id = str(random.randint(100000, 999999))
            if not Employee.objects.filter(jh_id=jh_id).exists():
                return jh_id

# Define the Team model after Employee
class Team(models.Model):
    team_id = models.CharField(db_column='TeamID', max_length=36, primary_key=True, default=uuid.uuid4, editable=False)
    team_name = models.CharField(db_column='TeamName', max_length=100)
    team_manager = models.ForeignKey('Employee', db_column='TeamManager', null=True, on_delete=models.SET_NULL, related_name='managed_teams')

    class Meta:
        db_table = 'Team'

    def __str__(self):
        return self.team_name


class Account(models.Model):
    account_id = models.CharField(db_column='AccountID', max_length=36, primary_key=True)
    account_name = models.CharField(db_column='AccountName', max_length=100)

    class Meta:
        db_table = 'Account'

    def __str__(self):
        return self.account_name

    
class Project(models.Model):
    project_id = models.CharField(db_column='ProjectID', max_length=36, primary_key=True)
    project_name = models.CharField(db_column='ProjectName', max_length=100)
    percentile = models.DecimalField(db_column='Percentile', max_digits=5, decimal_places=2, default=0)
    account = models.ForeignKey(Account, db_column='AccountID', null=True, on_delete=models.SET_NULL)
    project_manager = models.ForeignKey('Employee', db_column='ProjectManager', null=True, blank=True, on_delete=models.SET_NULL, related_name='managed_projects')


    class Meta:
        db_table = 'Project'

    def __str__(self):
        return self.project_name

class WorkHours(models.Model):
    entry_id = models.CharField(db_column='EntryID', max_length=36, primary_key=True, default=uuid.uuid4, editable=False)
    employee_id = models.ForeignKey('Employee', db_column='EmployeeID', on_delete=models.CASCADE)
    project_id = models.ForeignKey('Project', db_column='ProjectID', on_delete=models.CASCADE, null=True, blank=True)
    year_month = models.DateField(db_column='YearMonth')
    days_worked = models.IntegerField(db_column='DaysWorked')
    hours_worked = models.IntegerField(db_column='HoursWorked')
    actual_hours = models.DecimalField(db_column='ActualHours', max_digits=5, decimal_places=2, null=True, blank=True)
    estimated_hours = models.DecimalField(db_column='EstimatedHours', max_digits=5, decimal_places=2, null=True, blank=True)
    end_of_month_approval = models.BooleanField(db_column='EndOfMonthApproval', default=False)
    
    # ADD CALCULATED FIELDS
    hours_forecasted = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    pto_actual_days = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    percent_diff = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'WorkHours'


class PTO(models.Model):
    pto_id = models.CharField(
        db_column='PTOID',
        max_length=36,
        primary_key=True,
        default=uuid.uuid4,  # Automatically generate UUID
        editable=False
    )
    employee = models.ForeignKey(Employee, db_column='EmployeeID', on_delete=models.CASCADE, default='')
    year_month = models.DateField(db_column='YearMonth')
    pto_forecast = models.DecimalField(db_column='PTOForecast', max_digits=5, decimal_places=2, null=True, blank=True)
    actual_pto = models.DecimalField(db_column='ActualPTO', max_digits=5, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'PTO'

# models.py

class MonthlyHistory(models.Model):
    history_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column='HistoryID')
    jh_id = models.CharField(max_length=6, db_column='JHID')
    first_name = models.CharField(max_length=50, db_column='FirstName')
    last_name = models.CharField(max_length=50, db_column='LastName')
    team = models.CharField(max_length=100, blank=True, null=True, db_column='Team')
    department = models.CharField(max_length=100, blank=True, null=True, db_column='Department')
    project = models.CharField(max_length=100, blank=True, null=True, db_column='Project')
    pto_forecast = models.DecimalField(max_digits=6, decimal_places=2, db_column='PTOForecast')
    percent = models.DecimalField(max_digits=6, decimal_places=2, db_column='Percent')
    eom_approval = models.CharField(max_length=50, db_column='EOMApproval')
    hours_forecasted = models.DecimalField(max_digits=6, decimal_places=2, db_column='HoursForecasted')
    pto_actual = models.DecimalField(max_digits=6, decimal_places=2, db_column='PTOActual')
    actual_hours = models.DecimalField(max_digits=6, decimal_places=2, db_column='ActualHours')
    percent_diff = models.DecimalField(max_digits=6, decimal_places=2, db_column='PercentDiff')
    year_month = models.DateField(db_column='YearMonth')

    class Meta:
        db_table = 'MonthlyHistory'


