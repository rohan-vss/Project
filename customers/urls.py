from django.urls import path

from .views import (
    AddressDetailView,
    AddressListCreateView,
    CustomerProfileView,
    CustomerRegistrationView,
)


urlpatterns = [
    path(
        "register/",
        CustomerRegistrationView.as_view(),
        name="customer-register",
    ),
    path(
        "profile/",
        CustomerProfileView.as_view(),
        name="customer-profile",
    ),
    path(
        "profile/addresses/",
        AddressListCreateView.as_view(),
        name="address-list-create",
    ),
    path(
        "profile/addresses/<int:address_id>/",
        AddressDetailView.as_view(),
        name="address-detail",
    ),
]