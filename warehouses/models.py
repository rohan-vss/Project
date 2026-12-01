from django.db import models

# Create your models here.
class warehouse(models.Model):
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    warehouse_code = models.CharField(max_length=100, unique=True)
def __str__(self):
    return f"{self.name} ({self.warehouse_code})"