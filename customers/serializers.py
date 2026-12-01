from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import Address, Customer


User = get_user_model()


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = (
            "id",
            "address_line",
            "city",
            "state",
            "postal_code",
            "country",
            "address_type",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


class CustomerProfileSerializer(serializers.ModelSerializer):
    addresses = AddressSerializer(many=True, read_only=True)

    class Meta:
        model = Customer
        fields = (
            "id",
            "phone_number",
            "addresses",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "addresses",
            "created_at",
            "updated_at",
        )


class CustomerRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
    )
    password2 = serializers.CharField(write_only=True)

    phone_number = serializers.CharField(max_length=20)
    address = AddressSerializer()

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "A user with this username already exists."
            )

        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError(
                {"password2": "Passwords do not match."}
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        address_data = validated_data.pop("address")
        password = validated_data.pop("password")
        validated_data.pop("password2")

        user = User.objects.create_user(
            username=validated_data.pop("username"),
            email=validated_data.pop("email"),
            password=password,
            role=User.Role.CUSTOMER,
        )

        customer = Customer.objects.create(
            user=user,
            **validated_data,
        )

        Address.objects.create(
            customer=customer,
            **address_data,
        )

        return customer