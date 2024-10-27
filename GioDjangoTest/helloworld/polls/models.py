from django.db import models

# Create your models here.
class Department(models.Model):
    department_id = models.CharField(db_column='DepartmentID', max_length=36, primary_key=True)
    name = models.CharField(db_column='Name', max_length=100)

    class Meta:
        db_table = 'Department'

class Team(models.Model):
    team_id = models.CharField(db_column='TeamID', max_length=36, primary_key=True)
    team_name = models.CharField(db_column='TeamName', max_length=100)
    team_manager = models.CharField(db_column='TeamManager', max_length=36, null=True)

    class Meta:
        db_table = 'Team'

class Employee(models.Model):
    employee_id = models.CharField(db_column='EmployeeID', max_length=36, primary_key=True)
    name = models.CharField(db_column='Name', max_length=100)
    email = models.EmailField(db_column='Email', max_length=254, unique=True)
    password = models.CharField(db_column='Password', max_length=100)
    department_id = models.CharField(db_column='DepartmentID', max_length=36, null=True)
    team_id = models.CharField(db_column='TeamID', max_length=36, null=True)

    class Meta:
        db_table = 'Employee'

class Account(models.Model):
    account_id = models.CharField(db_column='AccountID', max_length=36, primary_key=True)
    account_name = models.CharField(db_column='AccountName', max_length=100)

    class Meta:
        db_table = 'Account'

class Project(models.Model):
    project_id = models.CharField(db_column='ProjectID', max_length=36, primary_key=True)
    project_name = models.CharField(db_column='ProjectName', max_length=100)
    account_id = models.CharField(db_column='AccountID', max_length=36, null=True)

    class Meta:
        db_table = 'Project'

class WorkHours(models.Model):
    entry_id = models.CharField(db_column='EntryID', max_length=36, primary_key=True)
    employee_id = models.CharField(db_column='EmployeeID', max_length=36)
    project_id = models.CharField(db_column='ProjectID', max_length=36)
    year_month = models.DateField(db_column='YearMonth')
    days_worked = models.IntegerField(db_column='DaysWorked')
    hours_worked = models.IntegerField(db_column='HoursWorked')
    actual_hours = models.DecimalField(db_column='ActualHours', max_digits=5, decimal_places=2)
    estimated_hours = models.DecimalField(db_column='EstimatedHours', max_digits=5, decimal_places=2)
    end_of_month_approval = models.BooleanField(db_column='EndOfMonthApproval', default=False)

    class Meta:
        db_table = 'WorkHours'

class PTO(models.Model):
    pto_id = models.CharField(db_column='PTOID', max_length=36, primary_key=True)
    employee_id = models.CharField(db_column='EmployeeID', max_length=36)
    year_month = models.DateField(db_column='YearMonth')
    pto_forecast = models.DecimalField(db_column='PTOForecast', max_digits=5, decimal_places=2)
    actual_pto = models.DecimalField(db_column='ActualPTO', max_digits=5, decimal_places=2)

    class Meta:
        db_table = 'PTO'