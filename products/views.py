from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from suppliers.models import Supplier

from .models import Product, SupplierProduct
from .serializers import ProductSerializer , SupplierProductSerializer




User = get_user_model()


def can_manage_products(user):
    return user.is_staff or user.role == User.Role.STAFF


class ProductView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if can_manage_products(request.user):
            products = Product.objects.all()
        else:
            products = Product.objects.filter(is_active=True)

        serializer = ProductSerializer(products, many=True)

        return Response(serializer.data)

    def post(self, request):
        if not can_manage_products(request.user):
            return Response(
                {
                    "detail": (
                        "Only staff users can create products."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = ProductSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        product = serializer.save()

        return Response(
            ProductSerializer(product).data,
            status=status.HTTP_201_CREATED,
        )


class ProductDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, product_id):
        if can_manage_products(request.user):
            product = get_object_or_404(
                Product,
                id=product_id,
            )
        else:
            product = get_object_or_404(
                Product,
                id=product_id,
                is_active=True,
            )

        return Response(ProductSerializer(product).data)

    def patch(self, request, product_id):
        if not can_manage_products(request.user):
            return Response(
                {
                    "detail": (
                        "Only staff users can update products."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        product = get_object_or_404(
            Product,
            id=product_id,
        )

        serializer = ProductSerializer(
            product,
            data=request.data,
            partial=True,
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        product = serializer.save()

        return Response(ProductSerializer(product).data)

class SupplierProductCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Only suppliers may create supplier-product offers.
        if request.user.role != User.Role.SUPPLIER:
            return Response(
                {
                    "detail": (
                        "Only supplier accounts can create "
                        "supplier-product offers."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # Get the supplier from the authenticated user.
        try:
            supplier = request.user.supplier_profile
        except Supplier.DoesNotExist:
            return Response(
                {"detail": "Supplier profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Never allow the client to choose a supplier.
        if "supplier_id" in request.data:
            return Response(
                {
                    "supplier_id": (
                        "Do not submit supplier_id. "
                        "It is determined from your account."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SupplierProductSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        product = serializer.validated_data["product"]

        # Prevent the same supplier from offering the same product twice.
        if SupplierProduct.objects.filter(
            supplier=supplier,
            product=product,
        ).exists():
            return Response(
                {
                    "detail": (
                        "You already have an offer for "
                        "this product."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with transaction.atomic():
                supplier_product = serializer.save(
                    supplier=supplier,
                )
        except IntegrityError:
            return Response(
                {
                    "detail": (
                        "This supplier-product offer "
                        "already exists."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            SupplierProductSerializer(supplier_product).data,
            status=status.HTTP_201_CREATED,
        )