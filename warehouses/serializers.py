from rest_framework import serializers
from .models import warehouse

class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = warehouse
        fields = (
            "id",
            "name",
            "location",
            "warehouse_code",
        )
        read_only_fields = (
            "id",
        )