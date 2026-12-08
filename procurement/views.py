from django.db.models.aggregates import Sum
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated, AllowAny

from warehouses.models import WarehouseStaff
from .models import (
    GoodsReceiptItem,
    ProcurementRequest,
    PurchaseOrder,
    SupplierQuotation,
)
from .serializers import (
    GoodsReceiptSerializer,
    ProcurementRequestSerializer,
    ProcurementRequestStatusSerializer,
    SupplierQuotationSerializer,
    SupplierRequestQuotationStatusChange,
    AdminStatusDecision,
    PurchaseOrderSerializers,
    SupplierPurchaseOrderStatus,
    WarehousePurchaseOrderSerializer,
)
from django.shortcuts import get_object_or_404
from django.db import IntegrityError, transaction


class ProcurementRequestView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]

        return [IsAuthenticated()]

    # fetching the req.
    def get(self, request, pk=None):

        if pk:
            try:
                procurement_request = ProcurementRequest.objects.get(pk=pk)
                serializer = ProcurementRequestSerializer(procurement_request)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except ProcurementRequest.DoesNotExist:
                return Response(
                    {"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND
                )

        else:
            procurement_requests = ProcurementRequest.objects.filter(
                status=ProcurementRequest.Status.PUBLISHED
            ).order_by("-created_at")
            serializer = ProcurementRequestSerializer(procurement_requests, many=True)
            return Response(serializer.data)

        # procurement_requests = ProcurementRequest.objects.all()
        # serializer = ProcurementRequestSerializer(procurement_requests, many=True)
        # return Response(serializer.data)

    # creating req.
    def post(self, request, format=None):
        serializer = ProcurementRequestSerializer(data=request.data)
        if serializer.is_valid():
            procurement_request = serializer.save(created_by=request.user)

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProcurementRequestStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):

        try:
            procurement_req = ProcurementRequest.objects.get(id=pk)
        except ProcurementRequest.DoesNotExist:
            return Response(
                {"error": "Request not found"}, status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProcurementRequestStatusSerializer(
            procurement_req, data=request.data
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Status updated success"}, status=status.HTTP_200_OK
            )
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SupplierQuotationStatusUpdate(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            supplier_req = SupplierQuotation.objects.get(id=pk)
        except SupplierQuotation.DoesNotExist:
            return Response(
                {"error": "Quotation not found "}, status=status.HTTP_404_NOT_FOUND
            )

        #  Check supplier ownership
        if supplier_req.supplier.user != request.user:
            return Response(
                {"error": "You are not authorized to update this quotation."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = SupplierRequestQuotationStatusChange(
            supplier_req, data=request.data
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Status updated success"},
                status=status.HTTP_200_OK,
            )
        else:
            return Response(serializer.errors, status.HTTP_400_BAD_REQUEST)


# supplier purchase order status update where he provides  a feedback whether he has accepted the purchase order or not
class SupplierPOStatusUpdate(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            supplier_req = PurchaseOrder.objects.get(id=pk)
        except PurchaseOrder.DoesNotExist:
            return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)
        if supplier_req.accepted_quotation.supplier.user != request.user:
            return Response(
                {"error": "You are not authorized."}, status=status.HTTP_403_FORBIDDEN
            )

        serializer = SupplierPurchaseOrderStatus(
            supplier_req, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# admin decision view
class AdminQuotationDecisionAPI(APIView):

    permission_classes = [IsAdminUser]

    def patch(self, request, pk):

        status_update = get_object_or_404(SupplierQuotation, id=pk)

        serializer = AdminStatusDecision(status_update, data=request.data)

        if serializer.is_valid():

            try:
                with transaction.atomic():
                    serializer.save()

                return Response(
                    {"message": "Status updated successfully"},
                    status=status.HTTP_200_OK,
                )

            except IntegrityError:
                return Response(
                    {
                        "error": "A quotation has already been accepted for this procurement request."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SupplierQuotationCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            procurement_request = ProcurementRequest.objects.get(pk=pk)
        except ProcurementRequest.DoesNotExist:
            return Response(
                {"error": "Procurement request not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check whether the logged-in user has a supplier profile
        supplier_profile = getattr(request.user, "supplier_profile", None)

        if not supplier_profile:
            return Response(
                {"error": "Only registered suppliers can submit quotations."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = SupplierQuotationSerializer(
            data=request.data,
            context={"request": request, "procurement_request": procurement_request},
        )

        serializer.is_valid(raise_exception=True)

        quotation = serializer.save(
            procurement_request=procurement_request, supplier=supplier_profile
        )

        return Response(
            {
                "message": "Quotation submitted successfully.",
                "quotation_id": quotation.id,
                "quotation": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class AdminQuotationView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, pk=None):
        if pk is not None:
            quotation = get_object_or_404(SupplierQuotation, pk=pk)
            serializer = SupplierQuotationSerializer(quotation)

        else:
            quotations = SupplierQuotation.objects.all()
            serializer = SupplierQuotationSerializer(quotations, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class SupplierQuotationView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):

        supplier = getattr(request.user, "supplier_profile", None)

        if not supplier:
            return Response(
                {"error": "Only registered suppliers can view their quotations."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if pk is not None:

            quotation = get_object_or_404(SupplierQuotation, pk=pk, supplier=supplier)

            serializer = SupplierQuotationSerializer(quotation)

            return Response(serializer.data, status=status.HTTP_200_OK)

        else:

            quotations = SupplierQuotation.objects.filter(supplier=supplier)

            serializer = SupplierQuotationSerializer(quotations, many=True)

            return Response(serializer.data, status=status.HTTP_200_OK)


# purchase order creation
class PurchaseOrderCreationAPI(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        serializer = PurchaseOrderSerializers(data=request.data)
        if serializer.is_valid():
            purchase_order = serializer.save(created_by=request.user)
            return Response(
                {
                    "message": "Purchase order created success",
                    "purchase_order": PurchaseOrderSerializers(purchase_order).data,
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# we have created this class where supplier can view their own purchase order that they have received from the admin
class SupplierViewPurchaseOrders(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        supplier = getattr(request.user, "supplier_profile", None)
        if supplier is None:
            return Response(
                {"error": "Only registered suppliers can view purchase orders."},
                status=status.HTTP_403_FORBIDDEN,
            )
        purchase_orders = PurchaseOrder.objects.filter(supplier=supplier)
        serializer = PurchaseOrderSerializers(purchase_orders, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class AdminPurchaseOrdersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        purchase_orders = PurchaseOrder.objects.all()
        serializers = PurchaseOrderSerializers(purchase_orders, many=True)
        return Response(serializers.data, status=status.HTTP_200_OK)


class WarehousePurchaseOrdersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        warehouse_id = (
            WarehouseStaff.objects.filter(user=request.user)
            .values_list("warehouse_id", flat=True)
            .first()
        )

        if warehouse_id is None:
            return Response(
                {"error": "You are not assigned to any warehouse."},
                status=status.HTTP_403_FORBIDDEN,
            )

        purchase_orders = (
            PurchaseOrder.objects.filter(warehouse_id=warehouse_id)
            .select_related(
                "supplier",
                "warehouse",
                "accepted_quotation__procurement_request",
            )
            .prefetch_related("items")
        )

        serializer = WarehousePurchaseOrderSerializer(purchase_orders, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class GoodsReceiptView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        # Step 1: Find the logged-in warehouse staff
        warehouse_staff = (
            WarehouseStaff.objects.filter(user=request.user)
            .select_related("warehouse")
            .first()
        )

        if warehouse_staff is None:
            return Response(
                {"error": "You are not assigned to any warehouse."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Step 2: Lock the Purchase Order while processing the receipt
        with transaction.atomic():

            purchase_order = (
                PurchaseOrder.objects.select_for_update()
                .filter(
                    id=pk,
                    warehouse=warehouse_staff.warehouse,
                )
                .first()
            )

            if purchase_order is None:
                return Response(
                    {"error": "Purchase Order not found in your warehouse."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # Step 3: Validate the receipt data
            serializer = GoodsReceiptSerializer(
                data=request.data,
                context={
                    "request": request,
                    "purchase_order": purchase_order,
                },
            )

            serializer.is_valid(raise_exception=True)

            # Step 4: Create the receipt and its items
            receipt = serializer.save()

            # Step 5: Get all items belonging to this Purchase Order
            purchase_order_items = list(purchase_order.items.all())

            # Step 6: Calculate cumulative received quantities
            received_quantities = dict(
                GoodsReceiptItem.objects.filter(
                    purchase_order_item__purchase_order=purchase_order
                )
                .values_list("purchase_order_item_id")
                .annotate(total_received=Sum("received_quantity"))
            )

            # Step 7: Check whether all items are fully received
            all_items_received = bool(purchase_order_items) and all(
                received_quantities.get(item.id, 0) >= item.ordered_quantity
                for item in purchase_order_items
            )

            # Check whether at least one item has been received
            any_item_received = any(
                received_quantities.get(item.id, 0) > 0 for item in purchase_order_items
            )

            # Step 8: Update Purchase Order status
            if all_items_received:
                purchase_order.status = PurchaseOrder.Status.RECEIVED

            elif any_item_received:
                purchase_order.status = PurchaseOrder.Status.PARTIALLY_RECEIVED

            else:
                purchase_order.status = PurchaseOrder.Status.DISPATCHED

            purchase_order.save(update_fields=["status", "updated_at"])

        # Step 9: Return the response
        return Response(
            {
                "message": "Goods receipt created successfully.",
                "receipt": serializer.data,
                "purchase_order_status": purchase_order.status,
            },
            status=status.HTTP_201_CREATED,
        )
