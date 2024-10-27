from django.db import models

class Person(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('employee', 'Employee'),
    ]

    name = models.CharField(max_length = 100)
    role = models.CharField(max_length = 10, choices = ROLE_CHOICES)

    def __str__(self):
        return self.name
