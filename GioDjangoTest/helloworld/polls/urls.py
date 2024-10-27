from django.urls import path
from . import views
from .views import landing_page

urlpatterns = [
    path('', landing_page, name='landing_page'),
    path('hello/', views.hello_world, name="hello_world"),
    path('upload_csv/', views.upload_csv, name='upload_csv'),

    path('employees/', views.employee_list, name='employee_list'),
    path('add_employee/', views.add_employee, name='add_employee'),
    path('edit_employee/<str:employee_id>/', views.edit_employee, name='edit_employee'),
    path('delete_employee/<str:employee_id>/', views.delete_employee, name='delete_employee'),

    path('departments/', views.department_list, name='department_list'),
    path('add_department/', views.add_department, name='add_department'),
    path('edit_department/<str:department_id>/', views.edit_department, name='edit_department'),
    path('delete_department/<str:department_id>/', views.delete_department, name='delete_department'), 

    path('teams/', views.team_list, name='team_list'),
    path('add_team/', views.add_team, name='add_team'),
    path('edit_team/<str:team_id>/', views.edit_team, name='edit_team'),
    path('delete_team/<str:team_id>/', views.delete_team, name='delete_team'),
    
    path('projects/', views.project_list, name='project_list'),
    path('workhours/', views.workhours_list, name='workhours_list'),
    path('pto/', views.pto_list, name='pto_list'),
    path('accounts/', views.account_list, name='account_list'),
]