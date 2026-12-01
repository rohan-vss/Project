from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Supplier
from .serializers import (
    SupplierProfileSerializer,
    SupplierRegistrationSerializer,
)

from rest_framework.permissions import AllowAny, IsAuthenticated
User = get_user_model()


class SupplierRegistrationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SupplierRegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        supplier = serializer.save()

        return Response(
            {
                "message": "Supplier registered successfully.",
                "user": {
                    "id": supplier.user.id,
                    "username": supplier.user.username,
                    "email": supplier.user.email,
                    "role": supplier.user.role,
                },
                "supplier": SupplierProfileSerializer(supplier).data,
            },
            status=status.HTTP_201_CREATED,
        )


class SupplierOnlyAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def check_supplier_role(self, request):
        if request.user.role != User.Role.SUPPLIER:
            return Response(
                {
                    "detail": (
                        "Only supplier accounts can access "
                        "this endpoint."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        return None

    def get_supplier_profile(self, request):
        try:
            return request.user.supplier_profile
        except Supplier.DoesNotExist:
            return None


class SupplierProfileView(SupplierOnlyAPIView):
    def get(self, request):
        role_error = self.check_supplier_role(request)

        if role_error:
            return role_error

        supplier = self.get_supplier_profile(request)

        if supplier is None:
            return Response(
                {"detail": "Supplier profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = SupplierProfileSerializer(supplier)

        return Response(serializer.data)

    def post(self, request):
        role_error = self.check_supplier_role(request)

        if role_error:
            return role_error

        if self.get_supplier_profile(request) is not None:
            return Response(
                {"detail": "Supplier profile already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = SupplierProfileSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        supplier = serializer.save(user=request.user)

        return Response(
            SupplierProfileSerializer(supplier).data,
            status=status.HTTP_201_CREATED,
        )

    def patch(self, request):
        role_error = self.check_supplier_role(request)

        if role_error:
            return role_error

        supplier = self.get_supplier_profile(request)

        if supplier is None:
            return Response(
                {"detail": "Supplier profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = SupplierProfileSerializer(
            supplier,
            data=request.data,
            partial=True,
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        supplier = serializer.save()

        return Response(
            SupplierProfileSerializer(supplier).data,
            status=status.HTTP_200_OK,
        )
