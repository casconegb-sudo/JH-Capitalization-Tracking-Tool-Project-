import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.core.exceptions import ValidationError
from django.db import IntegrityError  
from .models import Department, Team, Employee, Account, Project, WorkHours, PTO
from .forms import DepartmentForm, TeamForm, EmployeeForm, AccountForm, ProjectForm, WorkHoursForm, PTOForm, UploadCSVForm


def landing_page(request):
    return render(request, 'polls/landing_page.html')

def hello_world(request):
    return HttpResponse("Hello World!")

def upload_csv(request):
    if request.method == 'POST':
        form = UploadCSVForm(request.POST, request.FILES)
        if form.is_valid():
            # Process the uploaded CSV file
            uploaded_file = request.FILES['file']
            file_data = uploaded_file.read().decode('utf-8').splitlines()
            reader = csv.reader(file_data)

            # Collect data to pass to the template
            csv_content = []
            for row in reader:
                csv_content.append(row)

            return render(request, 'polls/upload_csv.html', {'form': form, 'csv_content': csv_content})

    else:
        form = UploadCSVForm()
    return render(request, 'polls/upload_csv.html', {'form': form})


# polls/views.py


from .models import Employee, Department, Team, Project, WorkHours, PTO, Account

def employee_list(request):
    employees = Employee.objects.all()
    return render(request, 'polls/employee_list.html', {'employees': employees})

def add_employee(request):
    if request.method == 'POST':
        employee_id = request.POST.get('employee_id')
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        department_id = request.POST.get('department_id')
        
        # Check if the department exists
        department = Department.objects.filter(department_id=department_id).first() if department_id else None

        # Create the employee with the department or None if no valid department was provided
        employee = Employee(
            employee_id=employee_id,
            name=name,
            email=email,
            password=password,
            department_id=department
        )
        
        try:
            employee.save()
            return redirect('employee_list')
        except IntegrityError:
            return render(request, 'polls/add_employee.html', {
                'error_message': "A valid department ID is required to add this employee. Please select a valid department."
            })

    departments = Department.objects.all()
    return render(request, 'polls/add_employee.html', {'departments': departments})

def edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)

    if request.method == 'POST':
        new_employee_id = request.POST.get('employee_id')
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        department_id = request.POST.get('department_id')

        # Check if the email is unique (ignoring the current employee)
        if Employee.objects.filter(email=email).exclude(employee_id=employee_id).exists():
            error_message = "The email is already in use by another employee."
            return render(request, 'polls/edit_employee.html', {'employee': employee, 'error_message': error_message})
        
        # Update the employee's fields
        employee.employee_id = new_employee_id
        employee.name = name
        employee.email = email
        employee.password = password
        employee.department_id = department_id  # Use department_id from the POST request

        try:
            employee.save()
            return redirect('employee_list')
        except IntegrityError as e:
            error_message = "An error occurred while saving. Please ensure the data is valid."
            return render(request, 'polls/edit_employee.html', {'employee': employee, 'error_message': error_message})

    departments = Department.objects.all()
    return render(request, 'polls/edit_employee.html', {'employee': employee, 'departments': departments})

def delete_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)
    employee.delete()
    return redirect('employee_list')

def team_list(request):
    teams = Team.objects.all()
    return render(request, 'polls/team_list.html', {'teams': teams})

def add_team(request):
    if request.method == 'POST':
        team_id = request.POST.get('team_id')
        team_name = request.POST.get('team_name')
        team_manager = request.POST.get('team_manager')

        # Check for unique team_id
        if Team.objects.filter(team_id=team_id).exists():
            error_message = "Team ID already exists. Please choose a different one."
            return render(request, 'polls/add_team.html', {'error_message': error_message})

        # Create new team
        team = Team(team_id=team_id, team_name=team_name, team_manager=team_manager)
        team.save()
        return redirect('team_list')

    return render(request, 'polls/add_team.html')

def edit_team(request, team_id):
    team = get_object_or_404(Team, team_id=team_id)

    if request.method == 'POST':
        new_team_id = request.POST.get('team_id')
        team_name = request.POST.get('team_name')
        team_manager = request.POST.get('team_manager')

        # Check for unique team_id
        if new_team_id != team_id and Team.objects.filter(team_id=new_team_id).exists():
            error_message = "This Team ID already exists. Please choose a different one."
            return render(request, 'polls/edit_team.html', {'team': team, 'error_message': error_message})

        # Update team attributes
        team.team_id = new_team_id
        team.team_name = team_name
        team.team_manager = team_manager
        team.save()

        return redirect('team_list')

    return render(request, 'polls/edit_team.html', {'team': team})

def delete_team(request, team_id):
    team = get_object_or_404(Team, team_id=team_id)
    team.delete()
    return redirect('team_list')

def project_list(request):
    projects = Project.objects.all()
    return render(request, 'polls/project_list.html', {'projects': projects})

def workhours_list(request):
    workhours = WorkHours.objects.all()
    return render(request, 'polls/workhours_list.html', {'workhours': workhours})

def pto_list(request):
    pto = PTO.objects.all()
    return render(request, 'polls/pto_list.html', {'pto': pto})

def account_list(request):
    accounts = Account.objects.all()
    return render(request, 'polls/account_list.html', {'accounts': accounts})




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