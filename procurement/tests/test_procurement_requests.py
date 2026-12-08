import pytest
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from procurement.models import ProcurementRequest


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
