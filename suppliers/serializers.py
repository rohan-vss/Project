from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import Supplier


User = get_user_model()


class SupplierProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = (
            "id",
            "company_name",
            "business_registration_number",
            "tax_identifier",
            "phone_number",
            "address_line",
            "city",
            "state",
            "postal_code",
            "country",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "status",
            "created_at",
            "updated_at",
        )


class SupplierRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
    )
    password2 = serializers.CharField(write_only=True)

    company_name = serializers.CharField(max_length=255)
    business_registration_number = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )
    tax_identifier = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )
    phone_number = serializers.CharField(max_length=20)

    address_line = serializers.CharField()
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )
    postal_code = serializers.CharField(max_length=20)
    country = serializers.CharField(max_length=100)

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
        password = validated_data.pop("password")
        validated_data.pop("password2")

        user = User.objects.create_user(
            username=validated_data.pop("username"),
            email=validated_data.pop("email"),
            password=password,
            role=User.Role.SUPPLIER,
        )

        return Supplier.objects.create(
            user=user,
            **validated_data,
        )