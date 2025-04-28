# This file contains the forms for the application.
# Created by: Giovanni Cascone
# Created: October 2024
# Modified by: Ryan Medlin & Joshua Freeman
# Last Modified: February 2025
# Modified by: Giovanni Cascone
# Last Modified: April 2025
# This program stores the forms for the Django application. The forms are used to create the input fields for the application.

from django import forms
import re
from .models import Department, Team, Employee, Project, WorkHours, PTO
from .Math_Functions import PercentDifference, HoursForcast, PTOactual, ActualHours

# This form is for the homepage of the application. It is used to display the month's information as well as receive user input for the month's new information.
class HomePage(forms.Form):
    employee_id = forms.ModelChoiceField(
        queryset=Employee.objects.all(),
        label="Employee ID",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    employee_last_name = forms.ModelChoiceField(
        queryset=Employee.objects.all(),
        label="Last Name",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    employee_first_name = forms.ModelChoiceField(
        queryset=Employee.objects.all(),
        label="First Name",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    team = forms.ModelChoiceField(
        queryset=Team.objects.all(),
        label="Team",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        label="Department",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    project = forms.ModelChoiceField(
        queryset=Project.objects.all(),
        label="Project",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    pto_forecast = forms.FloatField(
        label="PTO Forecast",
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'})
    )

    percent = forms.FloatField(
        label="Percent",
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'})
    )

    eom_approval = forms.BooleanField(
        label="End of Month Approval",
        widget=forms.CheckboxInput(attrs={'class': 'form-checkbox'})
    )

    hours_forecasted = forms.FloatField(
        label="Hours Forecasted",
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1'})
    )

    pto_actual_days = forms.FloatField(
        label="PTO Actual Days",
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'})
    )

    hours_actual = forms.FloatField(
        label="Hours Actual",
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.1'})
    )

    percent_diff = forms.FloatField(
        label="Percent Difference",
        widget=forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'})
    )

    def clean_percent_diff(self):
        cleaned_data = super().clean()
        hours_forecasted = cleaned_data.get("hours_forecasted")
        hours_actual = cleaned_data.get("hours_actual")
        if hours_forecasted and hours_actual:
            return PercentDifference(hours_forecasted, hours_actual)
        return cleaned_data.get("percent_diff")

    def clean_hours_forecasted(self):
        cleaned_data = super().clean()
        project = cleaned_data.get("project")
        if project:
            return HoursForcast(project)
        return cleaned_data.get("hours_forecasted")

    def clean_pto_actual_days(self):
        cleaned_data = super().clean()
        employee_id = cleaned_data.get("employee_id")
        if employee_id:
            return PTOactual(employee_id)
        return cleaned_data.get("pto_actual_days")

    def clean_hours_actual(self):
        cleaned_data = super().clean()
        employee_id = cleaned_data.get("employee_id")
        project = cleaned_data.get("project")
        if employee_id and project:
            return ActualHours(employee_id, project)
        return cleaned_data.get("hours_actual")


#This form is for uploading previous months' information as a CSV file into the database.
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
        
# forms.py
class EmployeeForm(forms.ModelForm):
    teams = forms.ModelMultipleChoiceField(
        queryset=Team.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Teams"
    )

    class Meta:
        model = Employee
        fields = ['jh_id', 'first_name', 'last_name', 'email', 'department', 'teams']

    def __init__(self, *args, **kwargs):
        team_queryset = kwargs.pop('team_queryset', None)
        super().__init__(*args, **kwargs)

        if team_queryset is not None:
            self.fields['teams'].queryset = team_queryset

        if self.instance.pk:
            self.fields['teams'].initial = self.instance.teams.all()

    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        if not re.match(r'^[A-Za-z]+$', first_name):
            raise forms.ValidationError("First name must contain only letters.")
        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        if not re.match(r'^[A-Za-z]+$', last_name):
            raise forms.ValidationError("Last name must contain only letters.")
        return last_name

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        if self.cleaned_data.get('teams'):
            instance.teams.set(self.cleaned_data['teams'])
        return instance


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['project_name']
        widgets = {
            'project_name': forms.TextInput(attrs={'class': 'form-select'}),
        }




class WorkHoursForm(forms.ModelForm):
    employee_id = forms.ModelChoiceField(
        queryset=Employee.objects.exclude(first_name='Giovanni', last_name='Cascone'),
        empty_label="Select Employee",
        label="Employee",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    team = forms.ModelChoiceField(
        queryset=Team.objects.all(),
        empty_label="Select Team",
        label="Team",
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
            'team',           
            'project_id', 
            'percentile', 
            'year_month', 
            'days_worked', 
            'hours_worked', 
            'actual_hours', 
            'estimated_hours', 
            'end_of_month_approval'
        ]
        widgets = {
            'percentile': forms.NumberInput(attrs={
                'class': 'form-input',
                'step': '0.01',
                'placeholder': 'Enter Percent'
            }),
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

    team = forms.ModelChoiceField(
        queryset=Team.objects.all(),
        label="Team",
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    project = forms.ModelChoiceField(
        queryset=Project.objects.all(),
        label="Project",
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = PTO
        fields = ['employee', 'team', 'project', 'year_month', 'pto_forecast', 'actual_pto']
        widgets = {
            'year_month': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'pto_forecast': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'actual_pto': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
        }

        
class LoginForm(forms.Form):
    username = forms.CharField(label='Username', max_length=150)
    password = forms.CharField(label='Password', widget=forms.PasswordInput) 