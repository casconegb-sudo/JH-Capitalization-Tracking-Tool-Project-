# This file contains the views for the Django application.
# Created by: Giovanni Cascone
# Created: October 2024
# Modified by: Giovanni Cascone, Ryan Medlin & Joshua Freeman
# Last Modified: April 2025
# Modified by: Giovanni Cascone
# Last Modified: April 2025
# This program stores the views for the Django application. The views are used to create the pages for the application.

import csv
import uuid
import decimal
from django.core.cache import cache
from collections import namedtuple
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
from django.views.decorators.csrf import csrf_protect
from django.http import JsonResponse
from polls.Math_Functions import CAPallocation, HoursForcast, PTOactual, ActualHours, PercentDifference
import io
import calendar
from datetime import date, datetime, timedelta
from django.db.models import Q
from django.middleware.csrf import rotate_token, get_token # type: ignore
from django.views.decorators.http import require_POST # type: ignore
from .models import Department, MonthlyHistory, Team, Employee, Account, Project, WorkHours, PTO
from .forms import DepartmentForm, LoginForm, TeamForm, EmployeeForm, AccountForm, ProjectForm, WorkHoursForm, PTOForm, UploadCSVForm
from .Math_Functions import PercentDifference, HoursForcast, PTOactual, ActualHours

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                if user.is_superuser or user.is_staff:
                    login(request, user)
                    return redirect('landing_page')  # Admin view

                try:
                    employee = Employee.objects.get(email=user.email)
                    is_manager = Team.objects.filter(team_manager=employee).exists()

                    if is_manager:
                        login(request, user)
                        return redirect('manager_landing_page')
                    else:
                        messages.error(request, "Access denied. You are no longer authorized.")
                        return redirect('login')
                except Employee.DoesNotExist:
                    messages.error(request, "Access denied. No employee record found.")
                    return redirect('login')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'polls/login.html', {'form': form})

def refresh_csrf_token(request):
    return JsonResponse({'csrfToken': get_token(request)})


@login_required
@never_cache
def logout_view(request):
    # Log out the user and clear the session
    logout(request)
    request.session.flush()  # Ensure session is completely cleared
    response = redirect('login')
    response.delete_cookie('sessionid')  # Delete session cookie
    response.delete_cookie('csrftoken')  # Delete CSRF token cookie

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':  # Handle AJAX logout
        return JsonResponse({'message': 'Logged out successfully'}, status=200)

    messages.success(request, "You have been logged out.")
    return response

@login_required
@never_cache
def landing_page(request):
    team_filter = request.GET.get('team', '')
    department_filter = request.GET.get('department', '')
    selected_month = request.GET.get('month', date.today().strftime('%Y-%m'))

    try:
        selected_date = datetime.strptime(selected_month, '%Y-%m').date().replace(day=1)
    except ValueError:
        selected_date = date.today().replace(day=1)

    # Format for current month
    month_name = selected_date.strftime('%B %Y')

    employees_qs = Employee.objects.select_related('department')

    if department_filter:
        employees_qs = employees_qs.filter(department__department_id=department_filter)

    result_rows = []

    for emp in employees_qs:
        # Only show employees with WorkHours entries for the selected month
        workhours_entries = WorkHours.objects.filter(employee_id=emp, year_month=selected_date)

        if not workhours_entries.exists():
            continue  # skip if no entries

        for wh in workhours_entries:
            if team_filter and (not wh.team or str(wh.team.team_id) != team_filter):
                continue

            pto = PTO.objects.filter(
                employee=emp,
                project=wh.project_id,
                team=wh.team,
                year_month=selected_date
            ).first()

            result_rows.append({
                'employee': emp,
                'team_name': wh.team.team_name if wh.team else 'No Team',
                'team': wh.team,
                'workhours': wh,
                'pto': pto,
            })

    context = {
        'employees': result_rows,
        'all_employees': Employee.objects.all(),
        'teams': Team.objects.all(),
        'projects': Project.objects.all(),
        'departments': Department.objects.all(),
        'team_filter': team_filter,
        'department_filter': department_filter,
        'selected_month': selected_month,
        'month_name': month_name,
    }

    return render(request, 'polls/landing_page.html', context)



@login_required
@never_cache
@require_POST
def create_workhours_entry(request):

    # Extract form data
    employee_id = request.POST.get('employee_id')
    team_id = request.POST.get('team_id')
    project_id = request.POST.get('project_id')
    department_id = request.POST.get('department_id')
    year_month = request.POST.get('month', date.today().strftime('%Y-%m'))

    try:
        # Convert and sanitize decimals
        pto_forecast = Decimal(request.POST.get('pto_forecast', '0').replace(',', '.'))
        percent = Decimal(request.POST.get('percent', '0.7').replace(',', '.'))
    except InvalidOperation:
        messages.error(request, "Invalid number input.")
        return redirect(f"/polls/landing/?month={year_month}")

    selected_date = datetime.strptime(year_month, "%Y-%m").date().replace(day=1)

    try:
        # Fetch model instances
        employee = Employee.objects.get(employee_id=employee_id)
        team = Team.objects.get(team_id=team_id)
        project = Project.objects.get(project_id=project_id)

        # 🔐 Safety checks
        pto_forecast = max(Decimal('0.00'), pto_forecast)
        percent = max(Decimal('0.00'), percent)
        hours_worked = Decimal('0.00')

        # Calculated fields (safe defaults)
        hours_forecasted = round(HoursForcast(hours_worked, percent, pto_forecast), 2) if percent > 0 else Decimal('0.00')
        actual_hours = round(ActualHours(percent), 2) if percent > 0 else Decimal('0.00')
        pto_actual = min(round(PTOactual(hours_worked), 2), pto_forecast)  # Prevent constraint fail
        percent_diff = Decimal('0.00')

        # Create WorkHours
        work_entry = WorkHours.objects.create(
            entry_id=uuid.uuid4(),
            employee_id=employee,
            project_id=project,
            team=team,
            year_month=selected_date,
            days_worked=0,
            hours_worked=0,
            actual_hours=0,
            estimated_hours=0,
            end_of_month_approval=False,
            hours_forecasted=0,
            pto_actual_days=0,
            percent_diff=0
        )

        # Create PTO
        PTO.objects.create(
            pto_id=uuid.uuid4(),
            employee=employee,
            project=project,
            team=team,
            year_month=selected_date,
            pto_forecast=pto_forecast,
            actual_pto=0
        )


        messages.success(request, "New entry created successfully.")

    except Exception as e:
        print(f"❌ Error saving new entry: {e}")
        messages.error(request, "Error creating entry.")

    return redirect(f"/polls/landing/?month={year_month}")


@login_required
@require_POST
def delete_workhours_entry(request, entry_id):
    try:
        work_entry = get_object_or_404(WorkHours, entry_id=entry_id)
        # Delete the related PTO entry first if it exists
        PTO.objects.filter(
            employee=work_entry.employee_id,
            project=work_entry.project_id,
            team=work_entry.team,
            year_month=work_entry.year_month
        ).delete()
        work_entry.delete()
        messages.success(request, "Entry deleted successfully.")
    except Exception as e:
        print(f"❌ Error deleting entry: {e}")
        messages.error(request, "Error deleting entry.")

    # Redirect back to landing with current filters
    month = request.GET.get('month', date.today().strftime('%Y-%m'))
    return redirect(f'/polls/landing/?month={month}')



@login_required
@never_cache
def history_page(request):
    # Get the current date and calculate the previous month
    current_date = datetime.today()
    first_day_of_previous_month = (current_date.replace(day=1) - timedelta(days=1)).replace(day=1)
    previous_month = first_day_of_previous_month.strftime('%Y-%m')  # Format as "YYYY-MM"

    # Get the selected month from the GET request, default to previous month
    selected_month = request.GET.get('month', previous_month)

    # Filter values
    team_filter = request.GET.get('team', '').strip()
    department_filter = request.GET.get('department', '').strip()

    # Get filter options
    teams = Team.objects.all()
    departments = Department.objects.all()

    # Query records
    records = MonthlyHistory.objects.all()

    # Parse and filter by selected month
    try:
        parsed_date = datetime.strptime(selected_month, "%Y-%m").date().replace(day=1)
        records = records.filter(year_month=parsed_date)
        month_name = parsed_date.strftime('%B %Y') 
    except ValueError:
        parsed_date = None
        month_name = "Invalid Date"

    # Apply optional filters
    if team_filter:
        records = records.filter(team=team_filter)
    if department_filter:
        records = records.filter(department=department_filter)

    context = {
        'history_data': records,
        'selected_month': selected_month,
        'month_name': month_name,  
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
    except Exception:
        messages.error(request, "Invalid month format.")
        return redirect('history_page')

    if not csv_file.name.endswith('.csv'):
        messages.error(request, "Please upload a valid CSV file.")
        return redirect('history_page')

    # Read and normalize CSV headers
    decoded_file = csv_file.read().decode('utf-8').splitlines()
    reader = csv.DictReader(decoded_file)

    # Normalize header keys
    reader.fieldnames = [field.lower().strip().replace(' ', '_') for field in reader.fieldnames]

    inserted, skipped = 0, 0

    for row in reader:
        jh_id = row.get('jh_id', '').strip()

        # Skip if no team and project information
        if not row.get('team', '').strip() or not row.get('project', '').strip():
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

    entry_id = request.POST.get("entry_id")
    pto_raw = request.POST.get("pto_forecast", "0")
    percent_raw = request.POST.get("percent", "0.7")
    selected_month_str = request.POST.get("month", None)

    if not entry_id or entry_id == "None":
        print(f"⚠️ Skipping update: Missing or invalid entry_id: {entry_id}")
        return JsonResponse(response_data)

    try:
        selected_month = datetime.strptime(selected_month_str, '%Y-%m').date().replace(day=1)
    except:
        selected_month = date.today().replace(day=1)

    try:
        workhours = WorkHours.objects.get(entry_id=entry_id)
        employee = workhours.employee_id
        project = workhours.project_id
        team = workhours.team

        # Normalize input with fallbacks
        try:
            pto_forecast = Decimal(pto_raw.replace(',', '.')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        except:
            pto_forecast = Decimal('0.00')

        try:
            percent = Decimal(percent_raw.replace(',', '.')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        except:
            percent = Decimal('0.70')

        if percent <= 0:
            percent = Decimal('0.70')
        if pto_forecast < 0:
            pto_forecast = Decimal('0.00')

        # Ensure PTO exists for the combination
        pto_entry, _ = PTO.objects.get_or_create(
            employee=employee,
            project=project,
            team=team,
            year_month=selected_month,
            defaults={'pto_forecast': pto_forecast, 'actual_pto': 0}
        )

        # Assign updated forecast
        pto_entry.pto_forecast = pto_forecast

        # Run calculations
        hours_worked = Decimal(workhours.hours_worked or 0)
        hours_forecasted = round(HoursForcast(hours_worked, percent, pto_forecast), 2)
        actual_hours = round(ActualHours(percent), 2)
        pto_actual = round(PTOactual(hours_worked), 2)

        percent_diff = Decimal('0.00')
        if hours_forecasted > 0:
            percent_diff = round(((actual_hours - hours_forecasted) / hours_forecasted) * 100, 2)

        # Cap values
        percent_diff = min(max(percent_diff, Decimal('-99999.99')), Decimal('99999.99'))

        # Save everything
        workhours.estimated_hours = hours_forecasted
        workhours.actual_hours = actual_hours
        workhours.hours_forecasted = hours_forecasted
        workhours.pto_actual_days = pto_actual
        workhours.percent_diff = percent_diff
        workhours.percentile = percent
        workhours.save()

        pto_entry.actual_pto = pto_actual
        pto_entry.save()

        # Send data back
        response_data[str(entry_id)] = {
            "hours_forecasted": float(hours_forecasted),
            "actual_hours": float(actual_hours),
            "pto_actual": float(pto_actual),
            "percent_diff": float(percent_diff)
        }

        print(f"✅ Processed entry {entry_id}:", response_data[str(entry_id)])

    except WorkHours.DoesNotExist:
        print(f"❌ WorkHours entry not found for entry_id: {entry_id}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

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
    employees = Employee.objects.select_related('department').prefetch_related('teams')

    teams = {team.team_id: team.team_name for team in Team.objects.all()}

    for employee in employees:
        # Get team_ids from ManyToMany relation
        direct_team_ids = list(employee.teams.values_list('team_id', flat=True))

        # Get all team_ids used in WorkHours
        workhours_team_ids = list(
            WorkHours.objects.filter(employee_id=employee.pk)
            .exclude(team__isnull=True)
            .values_list('team_id', flat=True)
            .distinct()
        )

        # Combine and remove duplicates
        all_team_ids = list(set(direct_team_ids + workhours_team_ids))

        # Get actual team objects
        all_teams = Team.objects.filter(team_id__in=all_team_ids)
        employee.teams_display = all_teams

    return render(request, 'polls/employee_list.html', {
        'employees': employees,
        'teams': teams
    })


@login_required
@never_cache
def add_employee(request):
    all_teams = Team.objects.all()

    if request.method == 'POST':
        form = EmployeeForm(request.POST, team_queryset=all_teams)
        if form.is_valid():
            employee = form.save()
            form.save_m2m()
            return redirect('employee_list')
    else:
        form = EmployeeForm(team_queryset=all_teams)

    departments = Department.objects.all()

    return render(request, 'polls/add_employee.html', {
        'form': form,
        'departments': departments,
        'teams': all_teams,
    })


# Edit an existing employee
@login_required
@never_cache
def edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)
    all_teams = Team.objects.all()

    # Combine teams from ManyToMany + WorkHours
    direct_team_ids = list(employee.teams.values_list('team_id', flat=True))
    workhours_team_ids = list(
        WorkHours.objects.filter(employee_id=employee.pk)
        .exclude(team__isnull=True)
        .values_list('team_id', flat=True)
        .distinct()
    )
    combined_team_ids = list(set(direct_team_ids + workhours_team_ids))

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee, team_queryset=all_teams)
        if form.is_valid():
            updated_employee = form.save()
            employee.teams.set(form.cleaned_data['teams'])
            messages.success(request, 'Employee updated successfully!')
            return redirect('employee_list')
    else:
        # Set initial to show all teams (including WorkHours teams)
        form = EmployeeForm(instance=employee, team_queryset=all_teams, initial={
            'teams': Team.objects.filter(team_id__in=combined_team_ids)
        })

    return render(request, 'polls/edit_employee.html', {
        'form': form,
        'employee': employee
    })




# Delete an employee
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
    employees = Employee.objects.select_related('department', 'team', 'project').all()
    ptos = PTO.objects.all()
    work_hours = WorkHours.objects.all()

    # Perform calculations
    data = []
    for employee in employees:
        data.append({
            'employee_id': employee.id,
            'employee_last_name': employee.last_name,
            'employee_first_name': employee.first_name,
            'team': employee.team.name,
            'department': employee.department.name,
            'project': employee.project.name,
            'pto_forecast': employee.pto_forecast,
            'percent': employee.percent,
            'eom_approval': employee.eom_approval,
            'hours_forecasted': HoursForcast(employee.hours_worked, employee.percent, employee.pto_forecast),
            'pto_actual_days': PTOactual(employee.hours_worked),
            'hours_actual': ActualHours(employee.hours_worked, employee.percent),
            'percent_diff': PercentDifference(employee.hours_actual, employee.hours_forecasted),
        })

    context = {'data': data}
    return render(request, 'polls/display_table.html', context)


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
    return redirect('team_list') 

@login_required
@never_cache
def generate_unique_id():
    import uuid
    return str(uuid.uuid4())


@login_required
@never_cache
def project_list(request):
    # Removed 'team' from select_related
    projects = Project.objects.select_related('account', 'project_manager')
    return render(request, 'polls/project_list.html', {'projects': projects})


@login_required
@never_cache
def add_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.project_id = str(uuid.uuid4())  # Generate UUID
            project.save()
            messages.success(request, "Project added successfully!")
            return redirect('project_list')
        else:
            print("Form errors:", form.errors)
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
            project.account = form.cleaned_data['account']
            project.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_list')
        else:
            print("Form errors:", form.errors)
    else:
        form = ProjectForm(instance=project)

    return render(request, 'polls/edit_project1.html', {
        'form': form,
        'project': project
    })



@login_required
@never_cache
def delete_project(request, project_id):
    project = get_object_or_404(Project, project_id=project_id)
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted successfully!')
        return redirect('project_list')
    return render(request, 'polls/delete_project.html', {'project': project})


@login_required
@never_cache
def workhours_list(request):
    workhours = WorkHours.objects.all()
    return render(request, 'polls/workhours_list.html', {'workhours': workhours})

@login_required
@never_cache
def add_workhours(request):
    cache.clear()
    if request.method == 'POST':
        form = WorkHoursForm(request.POST)
        if form.is_valid():
            workhour = form.save()

            PTO.objects.create(
                employee=workhour.employee_id,
                project=workhour.project_id,
                team=workhour.team,
                year_month=workhour.year_month,
                pto_forecast=0,
                actual_pto=0
            )

            return redirect('workhours_list')
    else:
        form = WorkHoursForm()

    return render(request, 'polls/add_workhours.html', {'form': form})



# Edit Work Hours
@login_required
@never_cache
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

@login_required
@never_cache
def delete_workhours(request, entry_id):
    workhour = get_object_or_404(WorkHours, entry_id=entry_id)

    if request.method == 'POST':
        # Try to find and delete the matching PTO record
        try:
            matching_pto = PTO.objects.get(
                employee=workhour.employee_id,
                project=workhour.project_id,
                team=workhour.team,
                year_month=workhour.year_month
            )
            matching_pto.delete()
        except PTO.DoesNotExist:
            pass  # It's okay if there's no matching PTO

        workhour.delete()
        messages.success(request, "WorkHours and matching PTO record deleted.")
        return redirect('workhours_list')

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

    return render(request, 'polls/confirm_delete.html', {'department': department})  

@login_required
@never_cache
def export_all_tables_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="landing_page_data.csv"'

    writer = csv.writer(response)

    # Write header
    writer.writerow([
        'JH ID', 'First Name', 'Last Name', 'Team', 'Project', 'Department',
        'PTO Forecast', 'Percent', 'EOM Approval', 'Hours Forecasted',
        'PTO Actual', 'Actual Hours', 'Percent Diff'
    ])

    # Loop through all employees and pull WorkHours/Team info from WorkHours table
    employees = Employee.objects.select_related('department') 

    for employee in employees:
        workhours_entries = WorkHours.objects.filter(employee_id=employee)

        for wh in workhours_entries:
            pto_entry = PTO.objects.filter(
                employee=employee,
                project=wh.project_id,
                team=wh.team,
                year_month=wh.year_month
            ).first()

            writer.writerow([
                employee.jh_id,
                employee.first_name,
                employee.last_name,
                wh.team.team_name if wh.team else "No Team",
                wh.project_id.project_name if wh.project_id else "No Project",
                employee.department.name if employee.department else "No Department",
                pto_entry.pto_forecast if pto_entry else "N/A",
                wh.percentile if wh.percentile is not None else "N/A",
                "Approved" if wh.end_of_month_approval else "Not Approved",
                wh.estimated_hours or 0,
                pto_entry.actual_pto if pto_entry else "N/A",
                wh.actual_hours or 0,
                round(((wh.actual_hours or 0) - (wh.estimated_hours or 1)) / (wh.estimated_hours or 1) * 100, 2) if wh.estimated_hours else "N/A"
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
        # Try to find and delete the matching WorkHours entry
        try:
            matching_wh = WorkHours.objects.get(
                employee_id=pto_record.employee,
                project_id=pto_record.project,
                team=pto_record.team,
                year_month=pto_record.year_month
            )
            matching_wh.delete()
        except WorkHours.DoesNotExist:
            pass  # No matching WorkHours entry is fine

        pto_record.delete()
        messages.success(request, "PTO and matching WorkHours record deleted.")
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
def manager_landing_page(request):
    user_email = request.user.email
    manager = Employee.objects.filter(email=user_email).first()

    # Get only the teams managed by this manager
    managed_teams = Team.objects.filter(team_manager=manager)
    managed_team_ids = managed_teams.values_list('team_id', flat=True)

    team_filter = request.GET.get('team', '')
    department_filter = request.GET.get('department', '')
    selected_month = request.GET.get('month', date.today().strftime('%Y-%m'))

    try:
        selected_date = datetime.strptime(selected_month, '%Y-%m').date().replace(day=1)
    except ValueError:
        selected_date = date.today().replace(day=1)

    month_name = selected_date.strftime('%B %Y')
    employees_qs = Employee.objects.select_related('department')

    if department_filter:
        employees_qs = employees_qs.filter(department__department_id=department_filter)

    result_rows = []

    for emp in employees_qs:
        workhours_entries = WorkHours.objects.filter(employee_id=emp, year_month=selected_date)

        for wh in workhours_entries:
            if wh.team_id not in managed_team_ids:
                continue  # 🔐 skip teams not managed by this user

            if team_filter and str(wh.team.team_id) != team_filter:
                continue

            pto = PTO.objects.filter(
                employee=emp,
                project=wh.project_id,
                team=wh.team,
                year_month=selected_date
            ).first()

            result_rows.append({
                'employee': emp,
                'team_name': wh.team.team_name if wh.team else 'No Team',
                'team': wh.team,
                'workhours': wh,
                'pto': pto,
            })

    context = {
        'employees': result_rows,
        'all_employees': Employee.objects.filter(teams__in=managed_teams).distinct(),
        'teams': managed_teams,  # 👈 Scoped team dropdown
        'projects': Project.objects.all(),
        'departments': Department.objects.all(),
        'team_filter': team_filter,
        'department_filter': department_filter,
        'selected_month': selected_month,
        'month_name': month_name,
    }


    return render(request, 'polls/manager_landing_page.html', context)




@login_required
@never_cache
def manager_employee_list(request):
    try:
        manager = Employee.objects.get(email=request.user.email)
    except Employee.DoesNotExist:
        return render(request, 'polls/manager_no_access.html', {
            'error': 'No associated employee record found for this user.'
        })

    # Teams this manager manages
    managed_teams = manager.managed_teams.all()
    managed_team_ids = managed_teams.values_list('team_id', flat=True)

    # Employees in those teams — through Employee.teams or WorkHours.team
    employees = Employee.objects.filter(
        Q(teams__in=managed_teams) |
        Q(workhours__team__in=managed_teams)
    ).select_related('department').distinct()

    # For each employee, get the list of teams they belong to, filtered to only the manager’s teams
    for emp in employees:
        # Gather both sources of teams: direct and via WorkHours
        direct_teams = emp.teams.filter(team_id__in=managed_team_ids)
        workhours_teams = Team.objects.filter(
            team_id__in=WorkHours.objects.filter(employee_id=emp.pk, team__in=managed_team_ids)
            .values_list('team_id', flat=True)
            .distinct()
        )
        # Merge both and remove duplicates
        combined = list(set(direct_teams) | set(workhours_teams))
        emp.filtered_teams = combined

    return render(request, 'polls/manager_employee_list.html', {
        'employees': employees
    })

@login_required
@never_cache
def manager_add_to_team(request):
    manager = Employee.objects.get(email=request.user.email)
    teams_managed = manager.managed_teams.all()
    selected_team_id = request.GET.get('team_id') or request.POST.get('team_id')

    if request.method == 'POST':
        employee_id = request.POST.get('employee_id')
        try:
            team = Team.objects.get(team_id=selected_team_id, team_manager=manager)
            employee = Employee.objects.get(employee_id=employee_id)
            team.employees.add(employee)
            messages.success(request, f"{employee.first_name} added to {team.team_name}.")
        except Exception as e:
            messages.error(request, f"Something went wrong: {e}")
        return redirect('manager_employee_list')

    # Only exclude employees already in the selected team
    if selected_team_id:
        selected_team = Team.objects.filter(team_id=selected_team_id, team_manager=manager).first()
        if selected_team:
            current_members = selected_team.employees.values_list('employee_id', flat=True)
            employees = Employee.objects.exclude(employee_id__in=current_members)
        else:
            employees = Employee.objects.none()
    else:
        employees = Employee.objects.none() 

    return render(request, 'polls/manager_add_to_team.html', {
        'employees': employees,
        'teams': teams_managed,
        'selected_team_id': selected_team_id
    })



@login_required
@never_cache
def manager_create_employee(request):
    try:
        # Convert logged-in user into Employee instance
        manager_employee = Employee.objects.get(email=request.user.email)
    except Employee.DoesNotExist:
        messages.error(request, "You are not associated with an employee record.")
        return redirect('landing_page') 

    managed_teams = Team.objects.filter(team_manager=manager_employee)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, team_queryset=managed_teams)
        if form.is_valid():
            employee = form.save()
            form.save_m2m()
            return redirect('manager_employee_list')
    else:
        form = EmployeeForm(team_queryset=managed_teams)

    departments = Department.objects.all()

    return render(request, 'polls/manager_create_employee.html', {
        'form': form,
        'departments': departments,
    })


@login_required
@never_cache
def manager_remove_from_team(request, employee_id):
    manager = get_object_or_404(Employee, email=request.user.email)
    employee = get_object_or_404(Employee, pk=employee_id)
    managed_teams = manager.managed_teams.filter(employees=employee)

    if request.method == 'POST':
        team_id = request.POST.get('team_id')
        team = get_object_or_404(Team, team_id=team_id, team_manager=manager)

        # Check for existing WorkHours with this employee/team combo
        has_workhours = WorkHours.objects.filter(employee_id=employee, team=team).exists()
        if has_workhours:
            messages.error(request, f"{employee.first_name} has WorkHours associated with {team.team_name}. Cannot remove from this team.")
            return redirect('manager_employee_list')

        # Proceed with removal
        team.employees.remove(employee)
        messages.success(request, f"{employee.first_name} removed from {team.team_name}.")
        return redirect('manager_employee_list')

    return render(request, 'polls/manager_confirm_remove.html', {
        'employee': employee,
        'teams': managed_teams
    })

@login_required
@never_cache
def manager_workhours_list(request):
    manager = Employee.objects.filter(email=request.user.email).first()
    managed_teams = Team.objects.filter(team_manager=manager)
    workhours = WorkHours.objects.filter(team__in=managed_teams)
    return render(request, 'polls/manager_workhours_list.html', {'workhours': workhours})


@login_required
@never_cache
def manager_add_workhours(request):
    cache.clear()
    manager = Employee.objects.filter(email=request.user.email).first()
    managed_teams = Team.objects.filter(team_manager=manager)
    managed_employees = Employee.objects.filter(teams__in=managed_teams).distinct()

    if request.method == 'POST':
        form = WorkHoursForm(request.POST)
        if form.is_valid():
            workhour = form.save(commit=False)
            if workhour.team in managed_teams and workhour.employee_id in managed_employees:
                workhour.save()

                # Create the corresponding PTO entry with 0 values
                PTO.objects.create(
                    employee=workhour.employee_id,
                    project=workhour.project_id,
                    team=workhour.team,
                    year_month=workhour.year_month,
                    pto_forecast=0,
                    actual_pto=0
                )

                return redirect('manager_workhours_list')
            else:
                messages.error(request, "You do not have permission to assign this employee or team.")
    else:
        form = WorkHoursForm()
        form.fields['employee_id'].queryset = managed_employees
        form.fields['team'].queryset = managed_teams

    return render(request, 'polls/manager_add_workhours.html', {'form': form})



@login_required
@never_cache
def manager_edit_workhours(request, entry_id):
    manager = Employee.objects.filter(email=request.user.email).first()
    managed_teams = Team.objects.filter(team_manager=manager)
    managed_employees = Employee.objects.filter(teams__in=managed_teams).distinct()

    workhour = get_object_or_404(WorkHours, entry_id=entry_id)
    if workhour.team not in managed_teams:
        messages.error(request, "You don't have permission to edit this entry.")
        return redirect('manager_workhours_list')

    if request.method == 'POST':
        form = WorkHoursForm(request.POST, instance=workhour)
        if form.is_valid():
            edited = form.save(commit=False)
            if edited.team in managed_teams and edited.employee_id in managed_employees:
                edited.save()
                return redirect('manager_workhours_list')
            else:
                messages.error(request, "Unauthorized update.")
    else:
        form = WorkHoursForm(instance=workhour)
        form.fields['employee_id'].queryset = managed_employees
        form.fields['team'].queryset = managed_teams

    return render(request, 'polls/manager_edit_workhours.html', {'form': form, 'workhour': workhour})

@login_required
@never_cache
def manager_delete_workhours(request, entry_id):
    workhour = get_object_or_404(WorkHours, entry_id=entry_id)

    if request.method == 'POST':
        try:
            matching_pto = PTO.objects.get(
                employee=workhour.employee_id,
                project=workhour.project_id,
                team=workhour.team,
                year_month=workhour.year_month
            )
            matching_pto.delete()
        except PTO.DoesNotExist:
            pass  # No matching PTO is acceptable

        workhour.delete()
        messages.success(request, "WorkHours and matching PTO record deleted.")
        return redirect('manager_workhours_list')

    return render(request, 'polls/manager_confirm_delete_workhours.html', {'workhour': workhour})



@login_required
@never_cache
@require_POST
def manager_create_workhours_entry(request):
    user_email = request.user.email
    manager = Employee.objects.filter(email=user_email).first()
    managed_teams = Team.objects.filter(team_manager=manager)
    managed_team_ids = set(managed_teams.values_list('team_id', flat=True))

    # Extract form data
    employee_id = request.POST.get('employee_id')
    team_id = request.POST.get('team_id')
    project_id = request.POST.get('project_id')
    department_id = request.POST.get('department_id')
    year_month = request.POST.get('month', date.today().strftime('%Y-%m'))

    try:
        pto_forecast = Decimal(request.POST.get('pto_forecast', '0').replace(',', '.'))
        percent = Decimal(request.POST.get('percent', '0.7').replace(',', '.'))
    except InvalidOperation:
        messages.error(request, "Invalid number input.")
        redirect_url = reverse("manager_landing_page") + f"?month={year_month}"
        return redirect(redirect_url)

    selected_date = datetime.strptime(year_month, "%Y-%m").date().replace(day=1)

    try:
        team = Team.objects.get(team_id=team_id)
        if team.team_id not in managed_team_ids:
            messages.error(request, "Unauthorized team selection.")
            redirect_url = reverse("manager_landing_page") + f"?month={year_month}"
            return redirect(redirect_url)

        employee = Employee.objects.get(employee_id=employee_id)
        if team not in employee.teams.all():
            messages.error(request, "This employee is not assigned to your selected team.")
            redirect_url = reverse("manager_landing_page") + f"?month={year_month}"
            return redirect(redirect_url)

        project = Project.objects.get(project_id=project_id)

        # Calculated fields
        pto_forecast = max(Decimal('0.00'), pto_forecast)
        percent = max(Decimal('0.00'), percent)
        hours_worked = Decimal('0.00')

        hours_forecasted = round(HoursForcast(hours_worked, percent, pto_forecast), 2) if percent > 0 else Decimal('0.00')
        actual_hours = round(ActualHours(percent), 2) if percent > 0 else Decimal('0.00')
        pto_actual = min(round(PTOactual(hours_worked), 2), pto_forecast)
        percent_diff = Decimal('0.00')

        WorkHours.objects.create(
            entry_id=uuid.uuid4(),
            employee_id=employee,
            project_id=project,
            team=team,
            year_month=selected_date,
            days_worked=0,
            hours_worked=0,
            actual_hours=0,
            estimated_hours=0,
            end_of_month_approval=False,
            hours_forecasted=0,
            pto_actual_days=0,
            percent_diff=0
        )

        PTO.objects.create(
            pto_id=uuid.uuid4(),
            employee=employee,
            project=project,
            team=team,
            year_month=selected_date,
            pto_forecast=pto_forecast,
            actual_pto=0
        )

        messages.success(request, "New entry created successfully.")

    except Exception as e:
        print(f"❌ Error saving new entry: {e}")
        messages.error(request, "Error creating entry.")

    redirect_url = reverse("manager_landing_page") + f"?month={year_month}"
    return redirect(redirect_url)

@login_required
@require_POST
def manager_delete_workhours_entry(request, entry_id):
    try:
        work_entry = get_object_or_404(WorkHours, entry_id=entry_id)
        # Delete the related PTO entry first if it exists
        PTO.objects.filter(
            employee=work_entry.employee_id,
            project=work_entry.project_id,
            team=work_entry.team,
            year_month=work_entry.year_month
        ).delete()
        work_entry.delete()
        messages.success(request, "Entry deleted successfully.")
    except Exception as e:
        print(f"❌ Error deleting entry: {e}")
        messages.error(request, "Error deleting entry.")

    # Redirect back to landing with current filters
    month = request.GET.get('month', date.today().strftime('%Y-%m'))
    return redirect(f'/polls/manager/landing/?month={month}')

@login_required
def manager_edit_employee(request, employee_id):
    manager = Employee.objects.filter(email=request.user.email).first()
    managed_teams = Team.objects.filter(team_manager=manager)

    employee = get_object_or_404(Employee, employee_id=employee_id)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        form.fields['teams'].queryset = managed_teams  # Limit choices

        if form.is_valid():
            form.save()
            return redirect('manager_employee_list')
    else:
        form = EmployeeForm(instance=employee)
        form.fields['teams'].queryset = managed_teams  # Limit choices

    departments = Department.objects.all()
    return render(request, 'polls/manager_edit_employee.html', {
        'form': form,
        'employee': employee,
        'departments': departments
    })

