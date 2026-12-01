from rest_framework import serializers

from .models import Product, SupplierProduct


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "sku",
            "description",
            "category",
            "selling_price",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


class SupplierProductSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    product_id = serializers.PrimaryKeyRelatedField(
        source="product",
        queryset=Product.objects.filter(is_active=True),
        write_only=True,
    )

    supplier = serializers.PrimaryKeyRelatedField(
        read_only=True,
    )

    minimum_order_quantity = serializers.IntegerField(
        min_value=1,
    )
    lead_time_days = serializers.IntegerField(
        min_value=0,
    )

    class Meta:
        model = SupplierProduct
        fields = (
            "id",
            "supplier",
            "product",
            "product_id",
            "supplier_sku",
            "purchase_price",
            "minimum_order_quantity",
            "lead_time_days",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "supplier",
            "product",
            "created_at",
            "updated_at",
        )

    def validate_purchase_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Purchase price must be greater than zero."
            )

        return value