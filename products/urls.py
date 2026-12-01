
from django.urls import path

from .views import (
    ProductDetailView,
    ProductView,
    SupplierProductCreateView,
)

urlpatterns = [
    path("products/", ProductView.as_view()),
    path("products/<int:product_id>/", ProductDetailView.as_view()),
    path("supplier-products/", SupplierProductCreateView.as_view()),
]
