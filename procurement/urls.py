from django.urls import path
from .views import (
    ProcurementRequestView,
    ProcurementRequestStatusUpdateView,
    SupplierQuotationCreateAPIView,
    AdminQuotationView,
    SupplierQuotationView,
    SupplierQuotationStatusUpdate,
    AdminQuotationDecisionAPI,
    PurchaseOrderCreationAPI,
    AdminPurchaseOrdersView,
    SupplierViewPurchaseOrders,
    SupplierPOStatusUpdate,
    WarehousePurchaseOrdersView,
    GoodsReceiptView,
)

urlpatterns = [
    path("requests/", ProcurementRequestView.as_view()),
    path("requests/<int:pk>/", ProcurementRequestView.as_view()),
    path("status_update/<int:pk>/", ProcurementRequestStatusUpdateView.as_view()),
    path("Quotation_send/<int:pk>/", SupplierQuotationCreateAPIView.as_view()),
    path("Admin/Quotation/view/", AdminQuotationView.as_view()),
    path("Admin/Quotation/view/<int:pk>/", AdminQuotationView.as_view()),
    path("Supplier/Quotation/view/", SupplierQuotationView.as_view()),
    path("Supplier/Quotation/view/<int:pk>/", SupplierQuotationView.as_view()),
    path(
        "Supplier/status/update/<int:pk>/",
        SupplierQuotationStatusUpdate.as_view(),
    ),
    path(
        "Admin/Quotation/status/update/<int:pk>/", AdminQuotationDecisionAPI.as_view()
    ),
    path("Admin/create/purchase_order/", PurchaseOrderCreationAPI.as_view()),
    path("Admin/purchase-order/", AdminPurchaseOrdersView.as_view()),
    path("supplier/purchase-order/", SupplierViewPurchaseOrders.as_view()),
    path("supplier/purchase-order/status/<int:pk>/", SupplierPOStatusUpdate.as_view()),
    path(
        "warehouse/purchase-orders/",
        WarehousePurchaseOrdersView.as_view(),
    ),
    path("Goods_receipt/<int:pk>/", GoodsReceiptView.as_view()),
]
