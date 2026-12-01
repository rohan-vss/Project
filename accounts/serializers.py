from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User


class RegistrationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password],
    )

    password2 = serializers.CharField(write_only=True)

    role = serializers.ChoiceField(
        choices=[
            (User.Role.CUSTOMER, "Customer"),
            (User.Role.SUPPLIER, "Supplier"),
        ]
    )

    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "password",
            "password2",
            "role",
        )

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError(
                {"password2": "Passwords do not match."}
            )

        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        # we use pop to remove password from  from the 
        # dictionary and stores it separately. We do this 
        # because the password must be passed to Django’s 
        # password-hashing logic.
        validated_data.pop("password2")

        return User.objects.create_user(
            password=password,
            **validated_data,
        )