# Ryan Medlin
# 10/20/2024
# This file contains the model for the Person class
# This includes selecting a role for the person from a list of choices

from django.db import models

class Person(models.Model):
    # Define the choices for the role field
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('employee', 'Employee'),
    ]

    # Define the name field with a maximum length of 100 characters
    name = models.CharField(max_length = 100)

    # Define the role field with choices from ROLE_CHOICES and a maximum length of 10 characters
    role = models.CharField(max_length = 10, choices = ROLE_CHOICES)

    # String representation of the Person object, returns the name
    def __str__(self):
        return self.name
