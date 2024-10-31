# Ryan Medlin
# 10/27/2024
# This file contains the form for the Person model

from django import forms
from .models import Person

# Defines a form for the Person model
# Specifies the fields to include in the form
class PersonForm(forms.ModelForm):
    class Meta:
        model = Person
        fields = ['name', 'role']
        