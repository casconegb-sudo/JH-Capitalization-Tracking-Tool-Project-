import csv
from pyexpat.errors import messages
from django.contrib import messages # type: ignore
from django.shortcuts import render, redirect, get_object_or_404 # type: ignore
from django.contrib.auth import authenticate, login # type: ignore
from django.contrib.auth.decorators import login_required # type: ignore
from django.http import HttpResponse # type: ignore
from django.core.exceptions import ValidationError # type: ignore
from django.db import IntegrityError   # type: ignore
from django.urls import reverse # type: ignore
import pandas as pd # type: ignore
import io
from django.views.decorators.http import require_POST # type: ignore
from .models import Department, Team, Employee, Account, Project, WorkHours, PTO
from .forms import DepartmentForm, LoginForm, TeamForm, EmployeeForm, AccountForm, ProjectForm, WorkHoursForm, PTOForm, UploadCSVForm

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('landing_page')  # Redirect to the landing page after login
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    
    return render(request, 'polls/login.html', {'form': form})

def landing_page(request):
    employees = Employee.objects.all()
    return render(request, 'polls/landing_page.html', {'employees': employees})

def search_employee(request):
    query = request.GET.get('query', '')
    employees = Employee.objects.filter(name__icontains=query) | Employee.objects.filter(employee_id__icontains=query)
    return render(request, 'your_template_name.html', {'employees': employees, 'query': query})

def employee_list(request):
    employees = Employee.objects.all()
    return render(request, 'polls/employee_list.html', {'employees': employees})

def add_employee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm()
    
    departments = Department.objects.all()  # Retrieve all departments
    teams = Team.objects.all()              # Retrieve all teams
    return render(request, 'polls/add_employee.html', {'form': form, 'departments': departments, 'teams': teams})

def edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)

    departments = Department.objects.all()  # Retrieve all departments
    teams = Team.objects.all()              # Retrieve all teams
    return render(request, 'polls/edit_employee.html', {'form': form, 'departments': departments, 'teams': teams, 'employee': employee})

def delete_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)

    if request.method == 'POST':
        employee.delete()
        return redirect('employee_list')  # Redirect to employee list after deletion

    return render(request, 'polls/confirm_delete_employee.html', {'employee': employee})  # Use the new template


def team_list(request):
    teams = Team.objects.all()
    return render(request, 'polls/team_list.html', {'teams': teams})

def add_team(request):
    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)  # Do not save to the database yet
            team_manager_id = request.POST.get('team_manager')  # Get the selected team manager ID from the form

            if team_manager_id:
                team.team_manager = team_manager_id  # Assign the team manager's ID
            else:
                team.team_manager = None  # Handle if no manager is selected

            team.save()  # Now save the team instance
            return redirect('team_list')  # Redirect to the team list page
    else:
        form = TeamForm()

    employees = Employee.objects.all()  # Get all employees for the dropdown
    return render(request, 'polls/add_team.html', {'form': form, 'employees': employees})

def edit_team(request, team_id):
    team = get_object_or_404(Team, team_id=team_id)
    if request.method == 'POST':
        team_name = request.POST.get('team_name')
        team_manager_id = request.POST.get('team_manager')  # Get updated Team Manager ID
        team_manager = get_object_or_404(Employee, employee_id=team_manager_id) if team_manager_id else None
        team.team_name = team_name
        team.team_manager = team_manager
        team.save()
        messages.success(request, 'Team updated successfully!')
        return redirect('team_list')
    employees = Employee.objects.all()  # Fetch all employees for the dropdown
    return render(request, 'polls/edit_team.html', {'team': team, 'employees': employees})


def delete_team(request, team_id):
    team = get_object_or_404(Team, team_id=team_id)
    team.delete()
    messages.success(request, 'Team deleted successfully!')
    return redirect('polls/team_list')

def generate_unique_id():
    import uuid
    return str(uuid.uuid4())



def project_list(request):
    projects = Project.objects.all()
    return render(request, 'polls/project_list.html', {'projects': projects})

def add_project(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        # Create a new project object and save it
        Project.objects.create(name=name, description=description)
        return redirect('project_list')  # Redirect to your project list page
    return render(request, 'polls/add_project.html')  # Adjust the template path

def edit_project(request, project_id):
    project = get_object_or_404(Project, project_id=project_id)  # Use project_id instead of id

    if request.method == 'POST':
        project.project_name = request.POST.get('project_name')  # Use the correct field names here
        # Add any other fields you want to edit
        project.save()
        return redirect('project_list')

    return render(request, 'polls/edit_project.html', {'project': project})

def delete_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if request.method == 'POST':
        project.delete()
        return redirect('project_list')  # Change this to your project's list view
    return render(request, 'polls/delete_project.html', {'project': project})



def workhours_list(request):
    workhours = WorkHours.objects.all()
    return render(request, 'polls/workhours_list.html', {'workhours': workhours})

# Add Work Hours
def add_workhours(request):
    if request.method == 'POST':
        form = WorkHoursForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('workhours_list')  # Redirect to work hours list after saving
    else:
        form = WorkHoursForm()
    return render(request, 'polls/add_workhours.html', {'form': form})

# Edit Work Hours
def edit_workhours(request, entry_id):
    workhour = get_object_or_404(WorkHours, entry_id=entry_id)
    if request.method == 'POST':
        form = WorkHoursForm(request.POST, instance=workhour)
        if form.is_valid():
            form.save()
            return redirect('workhours_list')
    else:
        form = WorkHoursForm(instance=workhour)
    return render(request, 'polls/edit_workhours.html', {'form': form, 'workhour': workhour})

# Delete Work Hours
def delete_workhours(request, entry_id):
    workhour = get_object_or_404(WorkHours, entry_id=entry_id)
    if request.method == 'POST':
        workhour.delete()
        return redirect('workhours_list')  # Redirect to work hours list after deletion
    return render(request, 'polls/confirm_delete_workhours.html', {'workhour': workhour})


# Department views
def department_list(request):
    departments = Department.objects.all()
    return render(request, 'polls/department_list.html', {'departments': departments})


def add_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'polls/add_department.html', {'form': form})

def edit_department(request, department_id):
    # Get the current department or return a 404 if not found
    department = get_object_or_404(Department, department_id=department_id)

    if request.method == 'POST':
        # Get the new department ID and name from the form
        new_department_id = request.POST.get('department_id')
        name = request.POST.get('name')

        # Check if the new ID is different from the current ID
        if new_department_id != department_id:
            # Check if the new ID already exists
            if Department.objects.filter(department_id=new_department_id).exists():
                error_message = "This Department ID already exists. Please choose a different one."
                return render(request, 'polls/edit_department.html', {
                    'department': department, 
                    'error_message': error_message
                })

            # If the ID is unique, we can update it safely
            department.department_id = new_department_id

        # Update the department's name regardless
        department.name = name
        
        # Save the changes to the database
        department.save()

        # Redirect to the department list after saving
        return redirect('department_list')

    # Render the edit department template with the current department data
    return render(request, 'polls/edit_department.html', {'department': department})

def delete_department(request, department_id):
    department = get_object_or_404(Department, department_id=department_id)

    if request.method == 'POST':
        department.delete()
        return redirect('department_list')  # Redirect to department list after deletion

    return render(request, 'polls/confirm_delete.html', {'department': department})  # Optional: show a confirmation page

def export_departments_csv(request):
    # Create the HttpResponse object with the appropriate CSV header.
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="departments.csv"'

    writer = csv.writer(response)
    writer.writerow(['ID', 'Name'])  # Write header

    # Fetch departments from the database
    departments = Department.objects.all().values_list('department_id', 'name')

    for department in departments:
        writer.writerow(department)  # Write each department

    return response


def upload_departments_csv(request):
    if request.method == 'POST':
        form = UploadCSVForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            try:
                # Read the CSV file into a DataFrame
                df = pd.read_csv(file)

                # Print the DataFrame's columns for debugging
                print("Columns in the DataFrame:", df.columns.tolist())  # List out columns

                # Check if the required columns exist
                if 'DepartmentID' not in df.columns or 'Name' not in df.columns:
                    messages.error(request, "CSV file must contain 'DepartmentID' and 'Name' columns.")
                    return redirect('department_list')

                # Remove rows with NaN values in 'DepartmentID' or 'Name'
                df.dropna(subset=['DepartmentID', 'Name'], inplace=True)

                # Loop through the DataFrame and save to the Department model
                for index, row in df.iterrows():
                    department_id = str(row['DepartmentID']).strip()  # Convert to string and strip whitespace
                    name = str(row['Name']).strip()

                    if department_id and name:  # Ensure both fields are not empty
                        department, created = Department.objects.get_or_create(
                            department_id=department_id,
                            defaults={'name': name}
                        )
                        if created:
                            print(f"Added department: {department_id} - {name}")
                        else:
                            print(f"Department already exists: {department_id} - {name}")
                    else:
                        messages.warning(request, f"Row {index} has missing required fields.")

                messages.success(request, 'Departments uploaded successfully.')
                return redirect('department_list')

            except pd.errors.EmptyDataError:
                messages.error(request, 'The uploaded CSV file is empty.')
                return redirect('department_list')
            except Exception as e:
                messages.error(request, f'An unexpected error occurred: {str(e)}')
                return redirect('department_list')
    else:
        form = UploadCSVForm()

    return render(request, 'polls/upload_departments_csv.html', {'form': form})
    

def pto_list(request):
    pto_records = PTO.objects.all()
    return render(request, 'polls/pto_list.html', {'pto': pto_records})

def add_pto(request):
    if request.method == 'POST':
        form = PTOForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('pto_list')
    else:
        form = PTOForm()
    return render(request, 'polls/add_pto.html', {'form': form})

def edit_pto(request, pto_id):
    pto_record = get_object_or_404(PTO, pto_id=pto_id)
    if request.method == 'POST':
        form = PTOForm(request.POST, instance=pto_record)
        if form.is_valid():
            form.save()
            return redirect('pto_list')
    else:
        form = PTOForm(instance=pto_record)
    return render(request, 'polls/edit_pto.html', {'form': form})

def delete_pto(request, pto_id):
    pto_record = get_object_or_404(PTO, pto_id=pto_id)
    if request.method == 'POST':
        pto_record.delete()
        return redirect('pto_list')
    return render(request, 'polls/pto_confirm_delete.html', {'pto_record': pto_record})



def account_list(request):
    accounts = Account.objects.all()
    return render(request, 'polls/account_list.html', {'accounts': accounts})

def add_account(request):
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse('account_list'))
    else:
        form = AccountForm()
    return render(request, 'polls/add_account.html', {'form': form})

def edit_account(request, account_id):
    account = get_object_or_404(Account, pk=account_id)
    if request.method == 'POST':
        form = AccountForm(request.POST, instance=account)
        if form.is_valid():
            form.save()
            return redirect(reverse('account_list'))
    else:
        form = AccountForm(instance=account)
    return render(request, 'polls/edit_account.html', {'form': form, 'account': account})

def delete_account(request, account_id):
    account = get_object_or_404(Account, pk=account_id)
    if request.method == 'POST':
        account.delete()
        return redirect(reverse('account_list'))
    return render(request, 'polls/delete_account.html', {'account': account})
