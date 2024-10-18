from django.urls import path
from . import views

urlpatterns = [
    path('testApp/', views.testApp, name = 'testApp'),
    path('health/', views.health_check, name = 'health_check'),
]

