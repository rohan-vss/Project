from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        CUSTOMER = "CUSTOMER", "Customer"
        SUPPLIER = "SUPPLIER", "Supplier"
        DRIVER = "DRIVER", "Driver"
        STAFF = "STAFF", "Staff"
        WAREHOUSE_STAFF = "WAREHOUSE_STAFF", "Warehouse Staff"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER,
    )
