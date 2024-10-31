from django.urls import path
from . import views

# Defines URL patterns for the testApp application
urlpatterns = [
    path('testApp/', views.testApp, name = 'testApp'),
    path('health/', views.health_check, name = 'health_check'),
    path('', views.person_list, name = 'person_list'),
    path('person/<int:pk>/', views.person_detail, name = 'person_detail'),
    path('person/new/', views.person_create, name = 'person_create'),
    path('person/<int:pl>/edit/', views.person_update, name = 'person_update'),
    path('person/<int:pk>/delete/', views.person_delete, name = 'person_delete'),
]

