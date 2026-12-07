from django.db import models

from accounts.models import User


# Create your models here.
class warehouse(models.Model):
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    warehouse_code = models.CharField(max_length=100, unique=True)


def __str__(self):
    return f"{self.name} ({self.warehouse_code})"


class WarehouseStaff(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    warehouse = models.ForeignKey(
        warehouse, on_delete=models.CASCADE, related_name="staff"
    )
