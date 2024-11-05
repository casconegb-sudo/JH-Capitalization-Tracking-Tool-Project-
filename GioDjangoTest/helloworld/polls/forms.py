from django import forms
from .models import Department, Team, Employee, Account, Project, WorkHours, PTO

class UploadCSVForm(forms.Form):
    file = forms.FileField(label='Upload CSV File')

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['department_id', 'name']

class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ['team_id', 'team_name', 'team_manager']

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['employee_id', 'name', 'email', 'password', 'department_id', 'team_id']

class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ['account_id', 'account_name']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['project_id', 'project_name', 'account_id']

class WorkHoursForm(forms.ModelForm):
    class Meta:
        model = WorkHours
        fields = ['entry_id', 'employee_id', 'project_id', 'year_month', 'days_worked', 'hours_worked', 'actual_hours', 'estimated_hours', 'end_of_month_approval']

class PTOForm(forms.ModelForm):
    class Meta:
        model = PTO
        fields = ['pto_id', 'employee_id', 'year_month', 'pto_forecast', 'actual_pto']

class LoginForm(forms.Form):
    username = forms.CharField(label='Username', max_length=150)
    password = forms.CharField(label='Password', widget=forms.PasswordInput) 