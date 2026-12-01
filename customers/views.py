from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Address, Customer
from .serializers import (
    AddressSerializer,
    CustomerProfileSerializer,
    CustomerRegistrationSerializer,
)
from rest_framework.permissions import AllowAny, IsAuthenticated

User = get_user_model()


class CustomerRegistrationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CustomerRegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        customer = serializer.save()

        return Response(
            {
                "message": "Customer registered successfully.",
                "user": {
                    "id": customer.user.id,
                    "username": customer.user.username,
                    "email": customer.user.email,
                    "role": customer.user.role,
                },
                "customer": CustomerProfileSerializer(customer).data,
            },
            status=status.HTTP_201_CREATED,
        )


class CustomerOnlyAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def check_customer_role(self, request):
        if request.user.role != User.Role.CUSTOMER:
            return Response(
                {
                    "detail": (
                        "Only customer accounts can access "
                        "this endpoint."
                    )
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        return None

    def get_customer_profile(self, request):
        try:
            return request.user.customer_profile
        except Customer.DoesNotExist:
            return None


class CustomerProfileView(CustomerOnlyAPIView):
    def get(self, request):
        role_error = self.check_customer_role(request)

        if role_error:
            return role_error

        customer = self.get_customer_profile(request)

        if customer is None:
            return Response(
                {"detail": "Customer profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = CustomerProfileSerializer(customer)

        return Response(serializer.data)

    def post(self, request):
        role_error = self.check_customer_role(request)

        if role_error:
            return role_error

        if self.get_customer_profile(request) is not None:
            return Response(
                {"detail": "Customer profile already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = CustomerProfileSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        customer = serializer.save(user=request.user)

        return Response(
            CustomerProfileSerializer(customer).data,
            status=status.HTTP_201_CREATED,
        )

    def patch(self, request):
        role_error = self.check_customer_role(request)

        if role_error:
            return role_error

        customer = self.get_customer_profile(request)

        if customer is None:
            return Response(
                {"detail": "Customer profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = CustomerProfileSerializer(
            customer,
            data=request.data,
            partial=True,
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        customer = serializer.save()

        return Response(
            CustomerProfileSerializer(customer).data,
            status=status.HTTP_200_OK,
        )


class AddressListCreateView(CustomerOnlyAPIView):
    def get(self, request):
        role_error = self.check_customer_role(request)

        if role_error:
            return role_error

        customer = self.get_customer_profile(request)

        if customer is None:
            return Response(
                {"detail": "Customer profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AddressSerializer(
            customer.addresses.all(),
            many=True,
        )

        return Response(serializer.data)

    def post(self, request):
        role_error = self.check_customer_role(request)

        if role_error:
            return role_error

        customer = self.get_customer_profile(request)

        if customer is None:
            return Response(
                {"detail": "Customer profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AddressSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        address = serializer.save(customer=customer)

        return Response(
            AddressSerializer(address).data,
            status=status.HTTP_201_CREATED,
        )


class AddressDetailView(CustomerOnlyAPIView):
    def get_address(self, customer, address_id):
        try:
            return customer.addresses.get(id=address_id)
        except Address.DoesNotExist:
            return None

    def get(self, request, address_id):
        role_error = self.check_customer_role(request)

        if role_error:
            return role_error

        customer = self.get_customer_profile(request)

        if customer is None:
            return Response(
                {"detail": "Customer profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        address = self.get_address(customer, address_id)

        if address is None:
            return Response(
                {"detail": "Address not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(AddressSerializer(address).data)

    def patch(self, request, address_id):
        role_error = self.check_customer_role(request)

        if role_error:
            return role_error

        customer = self.get_customer_profile(request)

        if customer is None:
            return Response(
                {"detail": "Customer profile not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        address = self.get_address(customer, address_id)

        if address is None:
            return Response(
                {"detail": "Address not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AddressSerializer(
            address,
            data=request.data,
            partial=True,
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        address = serializer.save()

        return Response(AddressSerializer(address).data)