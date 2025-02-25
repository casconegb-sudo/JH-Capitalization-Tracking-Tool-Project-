# This program stores the URL patterns for the Django application.
# Created by: Giovanni Cascone
# Created on: October 2024
# Modified by: Ryan Medlin & Joshua Freeman
# Last Modified: February 2025

from django.urls import path # type: ignore
from . import views
from .views import export_all_tables_csv, landing_page, login_view, calculate_data

urlpatterns = [
    path('', login_view, name='login'),
    path('landing/', landing_page, name='landing_page'),
    path('calculate_data/', calculate_data, name='calculate_data'),
    path('search_employee/', views.search_employee, name='search_employee'),

    path('employees/', views.employee_list, name='employee_list'),
    path('add_employee/', views.add_employee, name='add_employee'),
    path('edit_employee/<uuid:employee_id>/', views.edit_employee, name='edit_employee'),
    path('delete_employee/<str:employee_id>/', views.delete_employee, name='delete_employee'),

    path('departments/', views.department_list, name='department_list'),
    path('add_department/', views.add_department, name='add_department'),
    path('edit_department/<str:department_id>/', views.edit_department, name='edit_department'),
    path('delete_department/<str:department_id>/', views.delete_department, name='delete_department'),
    path('departments/export/csv/', export_all_tables_csv, name='export_all_tables_csv'), 
    path('upload_departments_csv/', views.upload_departments_csv, name='upload_departments_csv'),

    path('teams/', views.team_list, name='team_list'),
    path('add_team/', views.add_team, name='add_team'),
    path('edit_team/<str:team_id>/', views.edit_team, name='edit_team'),
    path('delete_team/<str:team_id>/', views.delete_team, name='delete_team'),
    
    path('projects/', views.project_list, name='project_list'),
    path('projects/add/', views.add_project, name='add_project'),
    path('projects/edit/<uuid:project_id>/', views.edit_project, name='edit_project'),  # Adjust to match the UUID type
    path('projects/delete/<uuid:project_id>/', views.delete_project, name='delete_project'),  # Change to uuid


    path('workhours/', views.workhours_list, name='workhours_list'),
    path('workhours/add/', views.add_workhours, name='add_workhours'),
    path('workhours/edit/<uuid:entry_id>/', views.edit_workhours, name='edit_workhours'),
    path('workhours/delete/<uuid:entry_id>/', views.delete_workhours, name='delete_workhours'),
   
    path('pto/', views.pto_list, name='pto_list'),
    path('pto/add/', views.add_pto, name='add_pto'),
    path('pto/edit/<str:pto_id>/', views.edit_pto, name='edit_pto'),
    path('pto/delete/<str:pto_id>/', views.delete_pto, name='delete_pto'),

    path('accounts/', views.account_list, name='account_list'),
    path('accounts/add/', views.add_account, name='add_account'),
    path('accounts/edit/<str:account_id>/', views.edit_account, name='edit_account'),
    path('accounts/delete/<str:account_id>/', views.delete_account, name='delete_account'),
    
]