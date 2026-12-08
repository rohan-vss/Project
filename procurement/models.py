from decimal import Decimal

from django.db import models
from django.conf import settings
from django.db.models import Q
from django.core.validators import MinValueValidator


# Create your models here.
class ProcurementRequest(models.Model):

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CLOSED = "closed", "Closed"
        CANCELLED = "cancelled", "Cancelled"

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )

    required_delivery_date = models.DateField()

    quotation_deadline = models.DateTimeField()

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_procurement_requests",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ProcurementRequestItem(models.Model):

    procurement_request = models.ForeignKey(
        ProcurementRequest, on_delete=models.CASCADE, related_name="items"
    )

    product = models.ForeignKey(
        "products.Product", on_delete=models.PROTECT, related_name="procurement_items"
    )

    required_quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    specifications = models.TextField(blank=True)

    def __str__(self):
        return f"{self.product} - {self.required_quantity}"


class SupplierQuotation(models.Model):

    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        WITHDRAWN = "withdrawn", "Withdrawn"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    procurement_request = models.ForeignKey(
        ProcurementRequest, on_delete=models.PROTECT, related_name="quotations"
    )

    supplier = models.ForeignKey(
        "suppliers.Supplier", on_delete=models.PROTECT, related_name="quotations"
    )

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.SUBMITTED
    )

    delivery_days = models.PositiveIntegerField()

    valid_until = models.DateField(null=True, blank=True, default=None)

    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["procurement_request", "supplier"],
                condition=Q(status__in=["submitted", "accepted"]),
                name="unique_active_supplier_quotation",
            ),
            models.UniqueConstraint(
                fields=["procurement_request"],
                condition=Q(status="accepted"),
                name="only_one_accepted_quotation_per_request",
            ),
        ]

    def __str__(self):
        return f"{self.supplier} - {self.procurement_request}"


class SupplierQuotationItem(models.Model):

    quotation = models.ForeignKey(
        SupplierQuotation, on_delete=models.CASCADE, related_name="items"
    )

    procurement_request_item = models.ForeignKey(
        ProcurementRequestItem, on_delete=models.PROTECT, related_name="quotation_items"
    )

    offered_quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.001"))],
    )

    remarks = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["quotation", "procurement_request_item"],
                name="unique_request_item_per_quotation",
            )
        ]

    def __str__(self):
        return f"{self.quotation} - {self.procurement_request_item.product}"


class ProcurementMessage(models.Model):

    procurement_request = models.ForeignKey(
        ProcurementRequest, on_delete=models.CASCADE, related_name="messages"
    )

    quotation = models.ForeignKey(
        SupplierQuotation,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="messages",
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sent_procurement_messages",
    )

    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="received_procurement_messages",
    )

    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender} to {self.receiver}"


class PurchaseOrder(models.Model):

    class Status(models.TextChoices):
        CREATED = "created", "Created"
        CONFIRMED = "confirmed", "Confirmed"
        DISPATCHED = "dispatched", "Dispatched"
        PARTIALLY_RECEIVED = "partially_received", "Partially Received"
        RECEIVED = "received", "Received"
        CANCELLED = "cancelled", "Cancelled"

    po_number = models.CharField(max_length=50, unique=True)

    accepted_quotation = models.OneToOneField(
        SupplierQuotation, on_delete=models.PROTECT, related_name="purchase_order"
    )

    supplier = models.ForeignKey(
        "suppliers.Supplier", on_delete=models.PROTECT, related_name="purchase_orders"
    )

    warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="purchase_orders"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_purchase_orders",
    )

    delivery_address_snapshot = models.TextField()

    billing_address_snapshot = models.TextField()

    expected_delivery_date = models.DateField()

    payment_terms = models.TextField(blank=True)

    status = models.CharField(
        max_length=30, choices=Status.choices, default=Status.CREATED
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.po_number


class PurchaseOrderItem(models.Model):

    purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.CASCADE, related_name="items"
    )

    source_quotation_item = models.OneToOneField(
        SupplierQuotationItem,
        on_delete=models.PROTECT,
        related_name="purchase_order_item",
    )

    product = models.ForeignKey(
        "products.Product",
        on_delete=models.PROTECT,
        related_name="purchase_order_items",
    )

    ordered_quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product} - {self.ordered_quantity}"


class GoodsReceipt(models.Model):

    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.PROTECT,
        related_name="goods_receipts",
    )

    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="goods_receipts",
    )

    received_at = models.DateTimeField(auto_now_add=True)

    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"Receipt for {self.purchase_order.po_number}"


class GoodsReceiptItem(models.Model):

    goods_receipt = models.ForeignKey(
        GoodsReceipt,
        on_delete=models.CASCADE,
        related_name="items",
    )

    purchase_order_item = models.ForeignKey(
        PurchaseOrderItem,
        on_delete=models.PROTECT,
        related_name="receipt_items",
    )

    received_quantity = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["goods_receipt", "purchase_order_item"],
                name="unique_po_item_per_goods_receipt",
            )
        ]

    def __str__(self):
        return f"{self.purchase_order_item.product} - {self.received_quantity}"
