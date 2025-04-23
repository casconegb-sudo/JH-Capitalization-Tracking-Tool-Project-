# This program stores the URL patterns for the Django application.
# Created by: Giovanni Cascone
# Created on: October 2024
# Modified by: Ryan Medlin & Joshua Freeman
# Last Modified: February 2025
# Modified by: Giovanni Cascone
# Last Modified: April 2025

from django.urls import path # type: ignore
from . import views
from .views import export_all_tables_csv, landing_page, login_view, calculate_data, manager_add_to_team, manager_remove_from_team, manager_employee_list, upload_monthly_csv, history_page, delete_month, manager_create_employee, create_workhours_entry, delete_workhours_entry, manager_landing_page, manager_add_workhours, manager_edit_workhours, manager_workhours_list, manager_create_workhours_entry, manager_delete_workhours, manager_delete_workhours_entry, manager_edit_employee
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('', views.login_view, name='login'),
    path('refresh-csrf/', views.refresh_csrf_token, name='refresh_csrf'),
    path('logout/', login_required(views.logout_view), name='logout'),
    
    path('landing/', login_required(landing_page), name='landing_page'),
    path('create_workhours_entry/', views.create_workhours_entry, name='create_workhours_entry'),
    path('landing/delete/<uuid:entry_id>/', views.delete_workhours_entry, name='delete_workhours_entry'),

    path('calculate_data/', login_required(calculate_data), name='calculate_data'),
    path('upload_monthly_csv/', views.upload_monthly_csv, name='upload_monthly_csv'),
    path('search_employee/', login_required(views.search_employee), name='search_employee'),

    path('employees/', login_required(views.employee_list), name='employee_list'),
    path('add_employee/', login_required(views.add_employee), name='add_employee'),
    path('edit_employee/<uuid:employee_id>/', login_required(views.edit_employee), name='edit_employee'),
    path('delete_employee/<str:employee_id>/', login_required(views.delete_employee), name='delete_employee'),

    path('departments/', login_required(views.department_list), name='department_list'),
    path('add_department/', login_required(views.add_department), name='add_department'),
    path('edit_department/<str:department_id>/', login_required(views.edit_department), name='edit_department'),
    path('delete_department/<str:department_id>/', login_required(views.delete_department), name='delete_department'),
    path('departments/export/csv/', login_required(export_all_tables_csv), name='export_all_tables_csv'),
    path('upload_departments_csv/', login_required(views.upload_departments_csv), name='upload_departments_csv'),

    path('teams/', login_required(views.team_list), name='team_list'),
    path('add_team/', login_required(views.add_team), name='add_team'),
    path('edit_team/<str:team_id>/', login_required(views.edit_team), name='edit_team'),
    path('delete_team/<str:team_id>/', login_required(views.delete_team), name='delete_team'),

    path('projects/', login_required(views.project_list), name='project_list'),
    path('projects/add/', login_required(views.add_project), name='add_project'),
    path('projects/edit/<uuid:project_id>/', login_required(views.edit_project), name='edit_project'),
    path('projects/delete/<uuid:project_id>/', login_required(views.delete_project), name='delete_project'),

    path('workhours/', login_required(views.workhours_list), name='workhours_list'),
    path('workhours/add/', login_required(views.add_workhours), name='add_workhours'),
    path('workhours/edit/<uuid:entry_id>/', login_required(views.edit_workhours), name='edit_workhours'),
    path('workhours/delete/<uuid:entry_id>/', login_required(views.delete_workhours), name='delete_workhours'),

    path('pto/', login_required(views.pto_list), name='pto_list'),
    path('pto/add/', login_required(views.add_pto), name='add_pto'),
    path('pto/edit/<str:pto_id>/', login_required(views.edit_pto), name='edit_pto'),
    path('pto/delete/<str:pto_id>/', login_required(views.delete_pto), name='delete_pto'),

    path('accounts/', login_required(views.account_list), name='account_list'),
    path('accounts/add/', login_required(views.add_account), name='add_account'),
    path('accounts/edit/<str:account_id>/', login_required(views.edit_account), name='edit_account'),
    path('accounts/delete/<str:account_id>/', login_required(views.delete_account), name='delete_account'),

    path('history/', views.history_page, name='history_page'),
    path('history/delete/', views.delete_month, name='delete_month'),



    path('manager/employees/', manager_employee_list, name='manager_employee_list'),
    path('manager/employees/add_to_team/', manager_add_to_team, name='manager_add_to_team'),
    path('manager/employees/delete/<uuid:employee_id>/', views.manager_remove_from_team, name='manager_remove_from_team'),
    path('manager/employees/create_employee/', manager_create_employee, name='manager_create_employee'),
    path('manager/employees/edit/<uuid:employee_id>/', views.manager_edit_employee, name='manager_edit_employee'),
    path('manager/landing/', login_required(manager_landing_page), name='manager_landing_page'),

    path('manager/workhours/', login_required(views.manager_workhours_list), name='manager_workhours_list'),
    path('manager/workhours/add/', login_required(views.manager_add_workhours), name='manager_add_workhours'),
    path('manager/workhours/edit/<uuid:entry_id>/', login_required(views.manager_edit_workhours), name='manager_edit_workhours'),
    path('manager/workhours/delete/<uuid:entry_id>/', login_required(views.manager_delete_workhours), name='manager_delete_workhours'),
    path('manager/create_workhours_entry/', views.manager_create_workhours_entry, name='manager_create_workhours_entry'),
    path('manager/landing/delete/<uuid:entry_id>/', views.manager_delete_workhours_entry, name='manager_delete_workhours_entry'),



]
