from django.db import models

# First I will create a basic model to see if I understand how this works

from django.db import models

class Item(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=5, decimal_places=2)
