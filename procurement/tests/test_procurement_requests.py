import pytest
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.utils import timezone

from rest_framework.test import APIClient

from warehouses.models import warehouse, WarehouseStaff
from suppliers.models import Supplier
from products.models import Product
from procurement.models import (
    ProcurementRequest,
    ProcurementRequestItem,
    SupplierQuotation,
    SupplierQuotationItem,
    PurchaseOrder,
    PurchaseOrder,
    PurchaseOrderItem,
)
from procurement.serializers import PurchaseOrderSerializers


@pytest.mark.django_db
def test_get_published_procurement_requests():

    # 1. Create a test user
    User = get_user_model()
    user = User.objects.create_user(username="testuser", password="TestPassword123!")

    # 2. Create one published procurement request
    published_request = ProcurementRequest.objects.create(
        title="Office Chairs",
        status=ProcurementRequest.Status.PUBLISHED,
        required_delivery_date=timezone.localdate() + timedelta(days=10),
        quotation_deadline=timezone.now() + timedelta(days=5),
        created_by=user,
    )

    # 3. Create one draft procurement request
    ProcurementRequest.objects.create(
        title="Office Tables",
        status=ProcurementRequest.Status.DRAFT,
        required_delivery_date=timezone.localdate() + timedelta(days=15),
        quotation_deadline=timezone.now() + timedelta(days=7),
        created_by=user,
    )

    # 4. Send GET request to the API
    client = APIClient()
    response = client.get("/api/procurement/requests/")

    # 5. Check the API response
    assert response.status_code == 200

    # 6. Check that only the published request is returned
    returned_ids = [item["id"] for item in response.data]

    assert published_request.id in returned_ids
    assert len(returned_ids) == 1


@pytest.mark.django_db
def test_get_procurement_requests_when_none_are_published():

    client = APIClient()

    response = client.get("/api/procurement/requests/")

    assert response.status_code == 200
    assert response.data == []


# -------------------------#
User = get_user_model()

WAREHOUSE_PO_URL = "/api/procurement/warehouse/purchase-orders/"


def create_warehouse_staff(username, warehouse_code):
    user = User.objects.create_user(
        username=username,
        password="TestPassword123!",
        role=User.Role.WAREHOUSE_STAFF,
    )

    assigned_warehouse = warehouse.objects.create(
        name=f"{username} Warehouse",
        location="Pune",
        warehouse_code=warehouse_code,
    )

    WarehouseStaff.objects.create(
        user=user,
        warehouse=assigned_warehouse,
    )

    return user, assigned_warehouse


def create_purchase_order(assigned_warehouse, created_by):

    supplier_user = User.objects.create_user(
        username="supplier_test",
        password="TestPassword123!",
        role=User.Role.SUPPLIER,
    )

    supplier = Supplier.objects.create(
        user=supplier_user,
        company_name="Test Supplier",
        phone_number="9876543210",
        address_line="Test Address",
        city="Pune",
        state="Maharashtra",
        postal_code="411001",
        country="India",
    )

    product = Product.objects.create(
        name="Office Chair",
        sku="CHAIR-TEST-001",
        selling_price=Decimal("1500.00"),
    )

    procurement_request = ProcurementRequest.objects.create(
        title="Office Furniture",
        description="Furniture requirement",
        status=ProcurementRequest.Status.PUBLISHED,
        required_delivery_date=timezone.localdate() + timedelta(days=30),
        quotation_deadline=timezone.now() + timedelta(days=5),
        created_by=created_by,
    )

    request_item = ProcurementRequestItem.objects.create(
        procurement_request=procurement_request,
        product=product,
        required_quantity=10,
        specifications="Office chair",
    )

    quotation = SupplierQuotation.objects.create(
        procurement_request=procurement_request,
        supplier=supplier,
        status=SupplierQuotation.Status.ACCEPTED,
        delivery_days=10,
    )

    quotation_item = SupplierQuotationItem.objects.create(
        quotation=quotation,
        procurement_request_item=request_item,
        offered_quantity=10,
        unit_price=Decimal("1400.00"),
    )

    purchase_order = PurchaseOrder.objects.create(
        po_number="PO-TEST-001",
        accepted_quotation=quotation,
        supplier=supplier,
        warehouse=assigned_warehouse,
        created_by=created_by,
        delivery_address_snapshot=assigned_warehouse.location,
        billing_address_snapshot="Test billing address",
        expected_delivery_date=timezone.localdate() + timedelta(days=20),
    )

    PurchaseOrder.objects.filter(pk=purchase_order.pk).update(
        status=PurchaseOrder.Status.DISPATCHED
    )

    return purchase_order


@pytest.mark.django_db
def test_warehouse_staff_can_view_assigned_purchase_orders():

    staff, assigned_warehouse = create_warehouse_staff(
        "warehouse_staff_1", "WH-TEST-001"
    )

    purchase_order = create_purchase_order(
        assigned_warehouse,
        staff,
    )

    client = APIClient()
    client.force_authenticate(user=staff)

    response = client.get(WAREHOUSE_PO_URL)

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == purchase_order.id


@pytest.mark.django_db
def test_warehouse_staff_get_empty_list_when_no_purchase_orders():

    staff, assigned_warehouse = create_warehouse_staff(
        "warehouse_staff_2", "WH-TEST-002"
    )

    client = APIClient()
    client.force_authenticate(user=staff)

    response = client.get(WAREHOUSE_PO_URL)

    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
def test_user_without_warehouse_assignment_gets_forbidden():

    user = User.objects.create_user(
        username="unassigned_user",
        password="TestPassword123!",
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get(WAREHOUSE_PO_URL)

    assert response.status_code == 403


@pytest.mark.django_db
def test_unauthenticated_user_cannot_view_purchase_orders():

    client = APIClient()

    response = client.get(WAREHOUSE_PO_URL)

    assert response.status_code == 401


# ----------------------#


@pytest.mark.django_db
def test_purchase_order_total_price():

    # 1. Create warehouse staff and assigned warehouse
    staff, assigned_warehouse = create_warehouse_staff(
        "total_price_staff",
        "WH-TOTAL-001",
    )

    # 2. Create Purchase Order
    purchase_order = create_purchase_order(
        assigned_warehouse,
        staff,
    )

    # 3. Get the quotation items created by the helper
    quotation_items = list(purchase_order.accepted_quotation.items.all())

    # 4. Create Purchase Order Items
    PurchaseOrderItem.objects.create(
        purchase_order=purchase_order,
        source_quotation_item=quotation_items[0],
        product=quotation_items[0].procurement_request_item.product,
        ordered_quantity=20,
        unit_price=Decimal("1500.00"),
    )

    # 5. Calculate total using serializer
    serializer = PurchaseOrderSerializers(purchase_order)

    # 6. Verify total price
    assert serializer.data["total_price"] == Decimal("30000.00")
