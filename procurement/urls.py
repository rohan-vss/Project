from django.urls import path
from .views import (
    ProcurementRequestView,
    ProcurementRequestStatusUpdateView,
    SupplierQuotationCreateAPIView,
)

urlpatterns = [
    path("requests/", ProcurementRequestView.as_view()),
    path("requests/<int:pk>/", ProcurementRequestView.as_view()),
    path("status_update/<int:pk>/", ProcurementRequestStatusUpdateView.as_view()),
    path("Quotation_send/<int:pk>/", SupplierQuotationCreateAPIView.as_view()),
]
