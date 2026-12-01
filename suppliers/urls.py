from django.urls import path

from .views import SupplierProfileView, SupplierRegistrationView


urlpatterns = [
    path(
        "register/",
        SupplierRegistrationView.as_view(),
        name="supplier-register",
    ),
    path(
        "profile/",
        SupplierProfileView.as_view(),
        name="supplier-profile",
    ),
]