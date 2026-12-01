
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

    # Accept product details as a nested object.
    product = ProductSerializer()

    supplier = serializers.PrimaryKeyRelatedField(
        read_only=True
    )

    purchase_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0.01,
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
            "created_at",
            "updated_at",
        )

    def create(self, validated_data):

        # Extract product details from the incoming data.
        product_data = validated_data.pop("product")

        # Get the supplier passed from the view.
        supplier = validated_data.pop("supplier")

        # First create the Product record.
        product = Product.objects.create(
            created_by_supplier=supplier,
            **product_data
        )

        # Then create the SupplierProduct record.
        supplier_product = SupplierProduct.objects.create(
            supplier=supplier,
            product=product,
            **validated_data
        )

        return supplier_product

    def validate_purchase_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Purchase price must be greater than zero."
            )

        return value
