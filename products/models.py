from django.db import models

class Product(models.Model):
    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)

    # Default selling price for customers
    selling_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    created_by_supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_products",
    )
    def __str__(self):
        return f"{self.name} ({self.sku})"


class SupplierProduct(models.Model):
    supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.PROTECT,
        # related_name="product_offers",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        # related_name="supplier_offers",
    )

    supplier_sku = models.CharField(
        max_length=100,
        blank=True,
    )
    purchase_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )
    minimum_order_quantity = models.PositiveIntegerField(default=1)
    lead_time_days = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["supplier", "product"],
                name="unique_supplier_product_offer",
            )
        ]

    def __str__(self):
        return f"{self.supplier.company_name} - {self.product.name}"


