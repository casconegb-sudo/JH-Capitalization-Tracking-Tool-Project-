# This file contains the views for the Django application.
# Created by: Giovanni Cascone
# Created: October 2024
# Modified by: Ryan Medlin & Joshua Freeman
# Last Modified: February 2025
# This program stores the views for the Django application. The views are used to create the pages for the application.

import csv
import uuid
import decimal
from django.core.cache import cache
from django.views.decorators.cache import never_cache
from pyexpat.errors import messages
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from django.contrib import messages # type: ignore
from django.shortcuts import render, redirect, get_object_or_404 # type: ignore
from django.contrib.auth import authenticate, login, logout # type: ignore
from django.contrib.auth.decorators import login_required # type: ignore
from django.http import HttpResponse # type: ignore
from django.core.exceptions import ValidationError # type: ignore
from django.db import IntegrityError   # type: ignore
from django.urls import reverse # type: ignore
import pandas as pd # type: ignore
from calendar import monthrange
from django.views.decorators.csrf import csrf_protect, csrf_exempt
from django.http import JsonResponse
from polls.Math_Functions import CAPallocation, HoursForcast, PTOactual, ActualHours, PercentDifference
import io
from datetime import date, datetime, timedelta
from django.db.models import Q
from django.views.decorators.http import require_POST # type: ignore
from .models import Department, MonthlyHistory, Team, Employee, Account, Project, WorkHours, DisplayValues
from .forms import DepartmentForm, LoginForm, TeamForm, EmployeeForm, AccountForm, ProjectForm, WorkHoursForm, UploadCSVForm
from .Math_Functions import PercentDifference, HoursForcast, PTOactual, ActualHours

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)

                # Check if this user is a team manager
                try:
                    employee = Employee.objects.get(email=user.username)
                    is_manager = Team.objects.filter(team_manager=employee).exists()
                    if is_manager:
                        return redirect('manager_employee_list')  # Manager view
                except Employee.DoesNotExist:
                    pass  # If not an employee, fallback to normal

                return redirect('landing_page')  # Admin view
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'polls/login.html', {'form': form})

@login_required
@never_cache
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')

@csrf_exempt
def logout_on_tab_close(request):
    if request.method == "POST":
        logout(request)
        request.session.flush()
        return JsonResponse({'message': 'Logged out on tab close'})
    return JsonResponse({'error': 'Invalid request method'}, status=405)

@login_required
@never_cache
def landing_page(request):
    team_filter = request.GET.get('team', '')
    department_filter = request.GET.get('department', '')
    selected_month = request.GET.get('month', date.today().strftime('%Y-%m'))

    # Convert selected month string to a date object (YYYY-MM-DD)
    try:
        selected_date = datetime.strptime(selected_month, '%Y-%m').date().replace(day=1)
    except ValueError:
        selected_date = date.today().replace(day=1)

    # Retrieve employees with optional filters
    employees = Employee.objects.select_related('team', 'department')

    if team_filter:
        employees = employees.filter(team__team_id=team_filter)
    if department_filter:
        employees = employees.filter(department__department_id=department_filter)

    # Retrieve WorkHours for the selected month
    workhours = WorkHours.objects.filter(year_month=selected_date).first()
    month_hours = workhours.MonthHours if workhours else 0
    month_days = workhours.MonthDays if workhours else 0

    # Preload DisplayValues for each employee for the selected month
    for employee in employees:
        employee.filtered_workhours = {
            'month_hours': month_hours,
            'month_days': month_days,
        }
        employee.filtered_display_values = DisplayValues.objects.filter(
            jh_id=employee.jh_id, year_month=selected_date
        ).first()

    # Prepare context for the template
    context = {
        'employees': employees,
        'teams': Team.objects.all(),
        'departments': Department.objects.all(),
        'team_filter': team_filter,
        'department_filter': department_filter,
        'selected_month': selected_month,
    }
    return render(request, 'polls/landing_page.html', context)



@login_required
@never_cache
def history_page(request):
    # Get the current date and calculate the previous month
    current_date = datetime.today()
    first_day_of_previous_month = (current_date.replace(day=1) - timedelta(days=1)).replace(day=1)
    previous_month = first_day_of_previous_month.strftime('%Y-%m')  # Format as "YYYY-MM"

    # Get the selected month from the GET request, default to previous month
    selected_month = request.GET.get('month', previous_month)

    # Get team and department filters
    team_filter = request.GET.get('team', '').strip()  # Stripped to avoid issues with empty spaces
    department_filter = request.GET.get('department', '').strip()

    # Debugging: Print the filter values
    print(f"Team Filter: {team_filter}, Department Filter: {department_filter}, Selected Month: {selected_month}")

    # Get the list of teams and departments for the filter options
    teams = Team.objects.all()
    departments = Department.objects.all()

    # Filter records by selected filters (team, department, and month)
    records = MonthlyHistory.objects.all()

    # Filter by selected month
    if selected_month:
        try:
            parsed_date = datetime.strptime(selected_month, "%Y-%m").date().replace(day=1)
            records = records.filter(year_month=parsed_date)
        except ValueError:
            parsed_date = None

    # Apply team filter if not empty
    if team_filter:
        records = records.filter(team=team_filter)

    # Apply department filter if not empty
    if department_filter:
        records = records.filter(department=department_filter)

    context = {
        'history_data': records,
        'selected_month': selected_month,
        'teams': teams,
        'departments': departments,
        'team_filter': team_filter,
        'department_filter': department_filter,
    }
    return render(request, 'polls/history.html', context)






@login_required
@never_cache
@require_POST
def upload_monthly_csv(request):
    csv_file = request.FILES.get('csv_file')
    month_str = request.POST.get('month')

    # Parse month
    try:
        selected_month = datetime.strptime(month_str, "%Y-%m").date().replace(day=1)
    except Exception as e:
        messages.error(request, "Invalid month format.")
        return redirect('history_page')

    if not csv_file.name.endswith('.csv'):
        messages.error(request, "Please upload a valid CSV file.")
        return redirect('history_page')

    decoded_file = csv_file.read().decode('utf-8').splitlines()
    reader = csv.DictReader(decoded_file)

    inserted, skipped = 0, 0

    for row in reader:
        jh_id = row.get('jh_id', '').strip()

        # Skip if this jh_id already exists for the selected month
        if MonthlyHistory.objects.filter(jh_id=jh_id, year_month=selected_month).exists():
            skipped += 1
            continue

        try:
            MonthlyHistory.objects.create(
                history_id=uuid.uuid4(),
                jh_id=jh_id,
                first_name=row.get('first_name', '').strip(),
                last_name=row.get('last_name', '').strip(),
                team=row.get('team', '').strip(),
                project=row.get('project', '').strip(),
                department=row.get('department', '').strip(),
                pto_forecast=Decimal(row.get('pto_forecast', 0)),
                percent=Decimal(row.get('percent', 0)),
                eom_approval=row.get('eom_approval', '').strip(),
                hours_forecasted=Decimal(row.get('hours_forecasted', 0)),
                pto_actual=Decimal(row.get('pto_actual', 0)),
                actual_hours=Decimal(row.get('actual_hours', 0)),
                percent_diff=Decimal(row.get('percent_diff', 0)),
                year_month=selected_month
            )
            inserted += 1
        except Exception as e:
            print(f"❌ Error processing row: {row} — {e}")
            skipped += 1

    messages.success(request, f"Upload complete. Inserted: {inserted}, Skipped: {skipped}.")
    return redirect(f'/polls/history/?month={selected_month.strftime("%Y-%m")}')


@csrf_protect
@login_required
def delete_month(request):
    if request.method == "POST":
        month = request.POST.get("month")
        try:
            parsed_date = datetime.strptime(month, "%Y-%m").date().replace(day=1)
            deleted_count, _ = MonthlyHistory.objects.filter(year_month=parsed_date).delete()
            messages.success(request, f"Deleted {deleted_count} record(s) for {month}.")
        except Exception as e:
            messages.error(request, f"Error deleting records: {e}")
    return redirect('history_page')


@login_required
@never_cache
@require_POST
def calculate_data(request):
    response_data = {}
    print("📥 Received POST request:", request.POST)

    today_month = date.today().replace(day=1)

    for employee in Employee.objects.all():
        pto_raw = request.POST.get(f'pto_forecast_{employee.employee_id}', '0')
        percent_raw = request.POST.get(f'percent_{employee.employee_id}', '0.7')

        try:
            # Normalize and convert input
            pto_forecast = Decimal(pto_raw.replace(',', '.')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            percent = Decimal(percent_raw.replace(',', '.')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

            # Sanitize values
            if percent <= 0:
                percent = Decimal('0.7')
            if pto_forecast < 0:
                pto_forecast = Decimal('0.00')

            # Get or create DisplayValues entry
            display_entry, _ = DisplayValues.objects.get_or_create(
                jh_id=employee.jh_id,
                year_month=today_month,
                defaults={
                    'pto_forecast': pto_forecast,
                    'percentage': percent,
                    'eom_approval': False,
                    'hours_forecasted': 0.0,
                    'pto_actual': 0.0,
                    'actual_hours': 0.0,
                    'percent_difference': 0.0
                }
            )
            display_entry.pto_forecast = pto_forecast
            display_entry.percentage = percent

            # Safely get WorkHours entry
            workhours = WorkHours.objects.filter(year_month=today_month).first()
            if not workhours:
                print(f"⚠️ No WorkHours for {employee.jh_id}, skipping.")
                continue

            hours_worked = Decimal(str(workhours.MonthHours or 0))

            # Run calculations
            hours_forecasted = round(HoursForcast(hours_worked, percent, pto_forecast), 2)
            actual_hours = round(ActualHours(percent), 2)
            pto_actual = round(PTOactual(hours_worked), 2)

            # Ensure forecasted hours > 0 before division
            if hours_forecasted == 0:
                percent_diff = Decimal('0.00')
            else:
                percent_diff = round(((actual_hours - hours_forecasted) / hours_forecasted) * 100, 2)

            # Cap percent_diff to avoid DB error
            percent_diff = min(max(percent_diff, Decimal('-99999.99')), Decimal('99999.99'))

            # Update DisplayValues entry
            display_entry.hours_forecasted = hours_forecasted
            display_entry.actual_hours = actual_hours
            display_entry.pto_actual = pto_actual
            display_entry.percent_difference = percent_diff
            display_entry.save()

            response_data[str(employee.employee_id)] = {
                "hours_forecasted": float(hours_forecasted),
                "actual_hours": float(actual_hours),
                "pto_actual": float(pto_actual),
                "percent_diff": float(percent_diff)
            }

            print(f"✅ Processed {employee.jh_id} →", response_data[str(employee.employee_id)])

        except (ValueError, TypeError, InvalidOperation) as e:
            print(f"❌ Error processing {employee.jh_id}: {e}")

    print("📌 Final response data:", response_data)
    return JsonResponse(response_data)


@login_required
@never_cache
def search_employee(request):
    query = request.GET.get('query', '')

    employees = Employee.objects.all()

    # Apply filters based on query
    if query:
        employees = employees.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(jh_id__icontains=query)
        )

    context = {
        'employees': employees,
        'query': query,
    }

    return render(request, 'polls/employee_list.html', context)

@login_required
@never_cache
def employee_list(request):
    employees = Employee.objects.select_related('department', 'team').all()
    return render(request, 'polls/employee_list.html', {'employees': employees})

@login_required
@never_cache
def add_employee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm()

    departments = Department.objects.all()  # Fetch all departments
    teams = Team.objects.all()              # Fetch all teams

    return render(request, 'polls/add_employee.html', {
        'form': form,
        'departments': departments,
        'teams': teams,
    })

@login_required
@never_cache
def edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'polls/edit_employee.html', {'form': form, 'employee': employee})

@login_required
@never_cache
def delete_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)
    if request.method == 'POST':
        employee.delete()
        return redirect('employee_list')
    return render(request, 'polls/confirm_delete_employee.html', {'employee': employee})

#defines the desplay table for the home page. May need some revision as we iron out the forms. Keep this section in mind.
@login_required
@never_cache
def display_table(request):
    # Get the selected month from the request (default to the current month)
    selected_month = request.GET.get('month', date.today().replace(day=1))

    # Ensure the selected_month is a valid date
    try:
        selected_month = date.fromisoformat(selected_month)
    except ValueError:
        selected_month = date.today().replace(day=1)

    # Query the DisplayValues table for the selected month
    display_values = DisplayValues.objects.filter(year_month=selected_month)

    # If no entries exist for the selected month, populate the table with default data
    if not display_values.exists():
        employees = Employee.objects.select_related('team', 'department').all()
        for employee in employees:
            DisplayValues.objects.create(
                entry_id=str(uuid.uuid4()),  # Generate a unique ID
                first_name=employee.first_name,
                last_name=employee.last_name,
                team_name=employee.team.team_name if employee.team else "No Team",
                project_name="No Project",  # Replace with actual logic if needed
                department_name=employee.department.name if employee.department else "No Department",
                pto_forecast=0.0,  # Default value
                percentage=0.7,  # Default value
                eom_approval=False,  # Default value
                hours_forecasted=0.0,  # Default value
                pto_actual=0.0,  # Default value
                actual_hours=0.0,  # Default value
                percent_difference=0.0,  # Default value
                year_month=selected_month
            )

        # Re-query the DisplayValues table after populating it
        display_values = DisplayValues.objects.filter(year_month=selected_month)

    # Prepare data for the template
    data = []
    for entry in display_values:
        data.append({
            'entry_id': entry.entry_id,
            'employee_id': entry.JHID,
            'first_name': entry.first_name,
            'last_name': entry.last_name,
            'team_name': entry.team_name,
            'project_name': entry.project_name,
            'department_name': entry.department_name,
            'pto_forecast': entry.pto_forecast,
            'percentage': entry.percentage,
            'eom_approval': entry.eom_approval,
            #The Hours Forecasted needs to use last months' information, and I am as of now not sure how to do so. Keep this function in mind for later revision.
            'hours_forecasted': HoursForcast(employee.hours_worked, employee.percent, employee.pto_forecast),
            'pto_actual_days': PTOactual(employee.hours_worked),
            'hours_actual': ActualHours(employee.hours_worked, employee.percent),
            'percent_diff': PercentDifference(employee.hours_actual, employee.hours_forecasted),
            'year_month': entry.year_month,
        })

    context = {
        'data': data,
        'selected_month': selected_month,
    }
    return render(request, 'polls/display_table.html', context)


#This is the function that creates new entries in the display table. It is called when the user clicks the "Add Entry" button on the display table page.
@login_required
@never_cache
@require_POST
def add_display_entry(request):
    selected_month = request.POST.get('year_month', date.today().replace(day=1))

    # Ensure the selected_month is a valid date
    try:
        selected_month = date.fromisoformat(selected_month)
    except ValueError:
        selected_month = date.today().replace(day=1)

    # Create a new entry in the DisplayValues table
    DisplayValues.objects.create(
        entry_id=str(uuid.uuid4()),  # Generate a unique ID
        first_name=request.POST.get('first_name', 'Unknown'),
        last_name=request.POST.get('last_name', 'Unknown'),
        team_name=request.POST.get('team_name', 'No Team'),
        project_name=request.POST.get('project_name', 'No Project'),
        department_name=request.POST.get('department_name', 'No Department'),
        pto_forecast=request.POST.get('pto_forecast', 0.0),
        percentage=request.POST.get('percentage', 0.7),
        eom_approval=request.POST.get('eom_approval', False),
        hours_forecasted=request.POST.get('hours_forecasted', 0.0),
        pto_actual=request.POST.get('pto_actual', 0.0),
        actual_hours=request.POST.get('actual_hours', 0.0),
        percent_difference=request.POST.get('percent_difference', 0.0),
        year_month=selected_month
    )

    return redirect('display_table')  # Redirect back to the display table


@login_required
@never_cache
def team_list(request):
    teams = Team.objects.all()
    return render(request, 'polls/team_list1.html', {'teams': teams})

@login_required
@never_cache
def add_team(request):
    # Clear the cache to ensure fresh data
    cache.clear()

    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save(commit=False)
            team_manager_id = request.POST.get('team_manager')  # Retrieve team manager ID from form
            if team_manager_id:
                # Assign team manager based on Employee ID
                team.team_manager = get_object_or_404(Employee, employee_id=team_manager_id)
            else:
                team.team_manager = None
            team.save()
            messages.success(request, 'Team added successfully!')
            return redirect('team_list')
        else:
            messages.error(request, 'There was an error with the form. Please correct the errors below.')
            print("Form errors:", form.errors)  # Debugging purposes
    else:
        form = TeamForm()

    # Fetch all employees for manager dropdown
    managers = Employee.objects.all()
    return render(request, 'polls/add_team.html', {'form': form, 'managers': managers})

@login_required
@never_cache
def edit_team(request, team_id):
    team = get_object_or_404(Team, team_id=team_id)
    employees = Employee.objects.all()  # Fetch all employees

    if request.method == 'POST':
        team_name = request.POST.get('team_name')
        team_manager_id = request.POST.get('team_manager')

        team.team_name = team_name
        team.team_manager = Employee.objects.get(employee_id=team_manager_id) if team_manager_id else None
        team.save()

        messages.success(request, 'Team updated successfully!')
        return redirect('team_list')

    return render(request, 'polls/edit_team.html', {'team': team, 'employees': employees})

@login_required
@never_cache
def delete_team(request, team_id):
    team = get_object_or_404(Team, team_id=team_id)
    team.delete()
    messages.success(request, 'Team deleted successfully!')
    return redirect('team_list')  # Use the named URL here

@login_required
@never_cache
def generate_unique_id():
    import uuid
    return str(uuid.uuid4())


@login_required
@never_cache
def project_list(request):
    projects = Project.objects.all().values(
        'project_id', 
        'project_name', 
        'percentile',  # Ensure this matches your MySQL column name
        'account__account_name'
    )
    return render(request, 'polls/project_list.html', {'projects': projects})

@login_required
@never_cache
def add_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.project_id = str(uuid.uuid4())  # Generate UUID
            project.percentile = form.cleaned_data.get('percentile', 0)  # Ensure `percentile` field is handled correctly
            project.save()

            messages.success(request, "Project added successfully!")
            return redirect('project_list')
        else:
            print("Form errors:", form.errors)  # Debugging
    else:
        form = ProjectForm()

    return render(request, 'polls/add_project.html', {'form': form})

@login_required
@never_cache
def edit_project(request, project_id):
    project = get_object_or_404(Project, project_id=project_id)

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            project = form.save(commit=False)
            project.percentile = form.cleaned_data.get('percentile', project.percentile)  # Ensure correct field name
            project.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_list')
        else:
            print("Form errors:", form.errors)  # Debugging
    else:
        form = ProjectForm(instance=project)

    return render(request, 'polls/edit_project1.html', {'form': form, 'project': project})

@login_required
@never_cache
def delete_project(request, project_id):
    project = get_object_or_404(Project, project_id=project_id)  # Use project_id instead of id
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted successfully!')
        return redirect('project_list')  # Redirect to the project list page
    return render(request, 'polls/delete_project.html', {'project': project})

@login_required
@never_cache
def workhours_list(request):
    workhours = WorkHours.objects.all()
    return render(request, 'polls/workhours_list.html', {'workhours': workhours})

# Add Work Hours
@login_required
@never_cache
def add_workhours(request):
    cache.clear()  # Clear the cache at the beginning of this view
    if request.method == 'POST':
        form = WorkHoursForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('workhours_list')  # Redirect to work hours list after saving
    else:
        form = WorkHoursForm()
    return render(request, 'polls/add_workhours.html', {'form': form})

# Edit Work Hours
@login_required
@never_cache
def edit_workhours(request, year_month):
    workhour = get_object_or_404(WorkHours, year_month=year_month)
    if request.method == 'POST':
        form = WorkHoursForm(request.POST, instance=workhour)
        if form.is_valid():
            form.save()
            return redirect('workhours_list')
    else:
        form = WorkHoursForm(instance=workhour)
    return render(request, 'polls/edit_workhours.html', {'form': form, 'workhour': workhour})

# Delete Work Hours
@login_required
@never_cache
def delete_workhours(request, entry_id):
    workhour = get_object_or_404(WorkHours, entry_id=entry_id)
    if request.method == 'POST':
        workhour.delete()
        return redirect('workhours_list')  # Redirect to work hours list after deletion
    return render(request, 'polls/confirm_delete_workhours.html', {'workhour': workhour})


# Department views
@login_required
@never_cache
def department_list(request):
    departments = Department.objects.all()
    return render(request, 'polls/department_list.html', {'departments': departments})

@login_required
@never_cache
def add_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'polls/add_department.html', {'form': form})

@login_required
@never_cache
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

@login_required
@never_cache
def delete_department(request, department_id):
    department = get_object_or_404(Department, department_id=department_id)

    if request.method == 'POST':
        department.delete()
        return redirect('department_list')  # Redirect to department list after deletion

    return render(request, 'polls/confirm_delete.html', {'department': department})  # Optional: show a confirmation page

@login_required
@never_cache
def export_all_tables_csv(request):
    # Create the HttpResponse object with the appropriate CSV header.
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="landing_page_data.csv"'

    writer = csv.writer(response)

    # Write CSV header
    writer.writerow([
        'JH ID', 'First Name', 'Last Name', 'Team', 'Project', 'Department',
        'PTO Forecast', 'Percent', 'EOM Approval', 'Hours Forecasted',
        'PTO Actual', 'Actual Hours', 'Percent Diff'
    ])

    # Query all employees
    for employee in Employee.objects.select_related('department', 'team'):
        workhours = WorkHours.objects.filter(employee_id=employee).first()
        pto_entry = PTO.objects.filter(employee=employee).first()

        # Fetch related fields
        jh_id = employee.jh_id
        first_name = employee.first_name
        last_name = employee.last_name
        team_name = employee.team.team_name if employee.team else "No Team"
        department_name = employee.department.name if employee.department else "No Department"
        project_name = workhours.project_id.project_name if workhours and workhours.project_id else "No Project"

        # PTO and Percent Values
        pto_forecast = pto_entry.pto_forecast if pto_entry else "N/A"
        percent = workhours.project_id.percentile if workhours and workhours.project_id else "N/A"

        # End of Month Approval
        eom_approval = "Approved" if workhours and workhours.end_of_month_approval else "Not Approved"

        # Calculated Fields (Ensure safe calculations)
        if workhours:
            hours_forecasted = workhours.estimated_hours if workhours.estimated_hours else 0
            actual_hours = workhours.actual_hours if workhours.actual_hours else 0
            percent_diff = round(((actual_hours - hours_forecasted) / hours_forecasted) * 100, 2) if hours_forecasted else "N/A"
        else:
            hours_forecasted, actual_hours, percent_diff = "N/A", "N/A", "N/A"

        # PTO Actual (Use function for calculation)
        pto_actual = pto_entry.actual_pto if pto_entry else "N/A"

        # Write row to CSV
        writer.writerow([
            jh_id, first_name, last_name, team_name, project_name, department_name,
            pto_forecast, percent, eom_approval, hours_forecasted,
            pto_actual, actual_hours, percent_diff
        ])

    return response


@login_required
@never_cache
def upload_departments_csv(request):
    if request.method == 'POST':
        form = UploadCSVForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES['file']
            try:
                # Read the CSV file into a DataFrame
                df = pd.read_csv(file)

                # Print the DataFrame's columns for debugging
                print("Columns in the DataFrame:", df.columns.tolist())

                # Check if required columns exist
                if 'DepartmentID' not in df.columns or 'Name' not in df.columns:
                    messages.error(request, "CSV file must contain 'DepartmentID' and 'Name' columns.")
                    return redirect('department_list')

                # Remove rows with NaN values in 'DepartmentID' or 'Name'
                df.dropna(subset=['DepartmentID', 'Name'], inplace=True)

                # Preview CSV data before saving
                csv_content = df.values.tolist()  # Convert DataFrame rows to list format

                # Loop through DataFrame to save
                for index, row in df.iterrows():
                    department_id = str(row['DepartmentID']).strip()
                    name = str(row['Name']).strip()

                    if department_id and name:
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

@login_required
@never_cache
def pto_list(request):
    pto_records = PTO.objects.all()
    pto_records = PTO.objects.exclude(pto_id=None).exclude(pto_id='')  
    return render(request, 'polls/pto_list.html', {'pto': pto_records})

@login_required
@never_cache
def add_pto(request):
    if request.method == 'POST':
        print("POST data:", request.POST)
        form = PTOForm(request.POST)
        if form.is_valid():
            print("Form is valid")
            form.save()
            return redirect('pto_list')
        else:
            print("Form errors:", form.errors)
    else:
        form = PTOForm()
    return render(request, 'polls/add_pto.html', {'form': form})



@login_required
@never_cache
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

@login_required
@never_cache
def delete_pto(request, pto_id):
    pto_record = get_object_or_404(PTO, pto_id=pto_id)
    if request.method == 'POST':
        pto_record.delete()
        return redirect('pto_list')
    return render(request, 'polls/pto_confirm_delete.html', {'pto_record': pto_record})


@login_required
@never_cache
def account_list(request):
    accounts = Account.objects.all()
    return render(request, 'polls/account_list.html', {'accounts': accounts})

@login_required
@never_cache
def add_account(request):
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse('account_list'))
    else:
        form = AccountForm()
    return render(request, 'polls/add_account.html', {'form': form})

@login_required
@never_cache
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

@login_required
@never_cache
def delete_account(request, account_id):
    account = get_object_or_404(Account, pk=account_id)
    if request.method == 'POST':
        account.delete()
        return redirect(reverse('account_list'))
    return render(request, 'polls/delete_account.html', {'account': account})

@login_required
@never_cache
def manager_employee_list(request):
    """Show only employees assigned to projects managed by the logged-in manager."""
    
    try:
        # Match Django User to Employee by email
        manager = Employee.objects.get(email=request.user.email)
    except Employee.DoesNotExist:
        return render(request, 'polls/manager_no_access.html', {
            'error': 'No associated employee record found for this user.'
        })

    # Get teams the manager is responsible for
    managed_teams = manager.managed_teams.all()  # Related name in Team model

    # Get employees in those teams
    employees = Employee.objects.filter(team__in=managed_teams).select_related('department', 'team')

    return render(request, 'polls/manager_employee_list.html', {
        'employees': employees
    })

@login_required
@never_cache
def manager_add_employee(request):
    """ Add an employee (manager can only assign to their project). """
    manager = request.user
    projects = Project.objects.filter(project_manager=manager)

    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee added successfully.")
            return redirect('manager_employee_list')
    else:
        form = EmployeeForm()

    return render(request, 'polls/manager_add_employee.html', {'form': form})


@login_required
@never_cache
def manager_edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, pk=employee_id)
    manager = request.user

    # Validate if this manager has permission
    if not WorkHours.objects.filter(employee_id=employee, project_id__project_manager=manager).exists():
        messages.error(request, "Access denied.")
        return redirect('manager_employee_list')

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, "Employee updated successfully.")
            return redirect('manager_employee_list')
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'polls/manager_edit_employee.html', {'form': form})


@login_required
@never_cache
def manager_delete_employee(request, employee_id):
    employee = get_object_or_404(Employee, pk=employee_id)
    manager = request.user

    if not WorkHours.objects.filter(employee_id=employee, project_id__project_manager=manager).exists():
        messages.error(request, "Access denied.")
        return redirect('manager_employee_list')

    if request.method == 'POST':
        employee.delete()
        messages.success(request, "Employee deleted.")
        return redirect('manager_employee_list')

    return render(request, 'polls/manager_confirm_delete.html', {'employee': employee})
