from django import forms
from .models import Department, Team, Employee, Account, Project, WorkHours, PTO

class UploadCSVForm(forms.Form):
    file = forms.FileField(label='Upload CSV File')

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['department_id', 'name']

class TeamForm(forms.ModelForm):
    team_manager = forms.ModelChoiceField(
        queryset=Employee.objects.all(),
        required=False,
        label="Team Manager",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Team
        fields = ['team_name', 'team_manager']
        
class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['first_name', 'last_name', 'email', 'department', 'team']


class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ['account_id', 'account_name']

class ProjectForm(forms.ModelForm):
    account = forms.ModelChoiceField(
        queryset=Account.objects.all(),  # Make sure this retrieves all accounts
        empty_label="Select Account",
        label="Account",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Project
        fields = ['project_name', 'percentile', 'account']
        widgets = {'percentile': forms.TextInput(attrs={'class': 'form-control'})}


class WorkHoursForm(forms.ModelForm):
    employee_id = forms.ModelChoiceField(
        queryset=Employee.objects.exclude(first_name='Giovanni', last_name='Cascone'),
        empty_label="Select Employee",
        label="Employee",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    project_id = forms.ModelChoiceField(
        queryset=Project.objects.all(),
        empty_label="Select Project",
        label="Project",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = WorkHours
        fields = [
            'employee_id', 
            'project_id', 
            'year_month', 
            'days_worked', 
            'hours_worked', 
            'actual_hours', 
            'estimated_hours', 
            'end_of_month_approval'
        ]
        widgets = {
            'year_month': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'days_worked': forms.NumberInput(attrs={'class': 'form-input'}),
            'hours_worked': forms.NumberInput(attrs={'class': 'form-input'}),
            'actual_hours': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1'}),
            'estimated_hours': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1'}),
            'end_of_month_approval': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }


class PTOForm(forms.ModelForm):
    employee = forms.ModelChoiceField(
        queryset=Employee.objects.all(),
        label="Employee",
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = PTO
        fields = ['employee', 'year_month', 'pto_forecast', 'actual_pto']
        widgets = {
            'year_month': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'pto_forecast': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'actual_pto': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
        }
        
class LoginForm(forms.Form):
    username = forms.CharField(label='Username', max_length=150)
    password = forms.CharField(label='Password', widget=forms.PasswordInput) 