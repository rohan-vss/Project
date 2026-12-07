from rest_framework import serializers

from accounts.models import User
from .models import WarehouseStaff, warehouse


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = warehouse
        fields = (
            "id",
            "name",
            "location",
            "warehouse_code",
        )
        read_only_fields = ("id",)


class WarehouseStaffSerializer(serializers.ModelSerializer):

    class Meta:
        model = WarehouseStaff
        fields = ["id", "user", "warehouse"]
        read_only_fields = ["id"]

    def validate_user(self, value):
        if value.role != User.Role.WAREHOUSE_STAFF:
            raise serializers.ValidationError(
                "Selected user must have Warehouse Staff role."
            )

        if WarehouseStaff.objects.filter(user=value).exists():
            raise serializers.ValidationError(
                "This user is already assigned to a warehouse."
            )

        return value
