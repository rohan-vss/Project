from rest_framework import serializers
from .models import ProcurementRequest, ProcurementRequestItem


class ProcurementRequestItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProcurementRequestItem
        fields = ["id", "product", "required_quantity", "specifications"]
        read_only_fields = ["id"]

    # create this function to validate required_quantity to be greater than zero
    def validate_required_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Required quantity must be greater than zero."
            )
        return value


class ProcurementRequestSerializer(serializers.ModelSerializer):
    #  one procurement request can have many items,
    # so that why we have to use many=True in the items field
    # if we dont mention many=True, then we cannot create
    # multiple items in one procurement request, and we will get an error
    items = ProcurementRequestItemSerializer(many=True)

    class Meta:
        model = ProcurementRequest
        fields = [
            "id",
            "title",
            "description",
            "required_delivery_date",
            "quotation_deadline",
            "status",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at"]

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("At least one product is required.")

        product_ids = [item["product"].id for item in value]

        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError(
                "Duplicate products are not allowed in one request."
            )

        return value

    def validate(self, attrs):
        quotation_deadline = attrs.get("quotation_deadline")
        required_delivery_date = attrs.get("required_delivery_date")

        if quotation_deadline and required_delivery_date:
            if quotation_deadline.date() >= required_delivery_date:
                raise serializers.ValidationError(
                    {
                        "quotation_deadline": "Quotation deadline must be before the required delivery date."
                    }
                )

        return attrs

    # reason behing to create this function is to create a procurement request and its items in one go,
    # instead of creating procurement request first and then creating items one by one, we can create all at once, and this function will handle that,
    #  and also it will validate the items and procurement request data
    # so we dont need to create a separate view for creating items, we can create items along with procurement request in one go, and this function will handle that

    def create(self, validated_data):

        items_data = validated_data.pop("items")

        procurement_request = ProcurementRequest.objects.create(**validated_data)

        for item_data in items_data:
            ProcurementRequestItem.objects.create(
                procurement_request=procurement_request, **item_data
            )

        return procurement_request


class ProcurementRequestStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProcurementRequest
        fields = ["id", "status"]
        read_only_fields = ["id"]

    def validate_status(self, value):

        current_status = self.instance.status

        allowed_transitions = {
            ProcurementRequest.Status.DRAFT: [
                ProcurementRequest.Status.PUBLISHED,
                ProcurementRequest.Status.CANCELLED,
            ],
            ProcurementRequest.Status.PUBLISHED: [
                ProcurementRequest.Status.CLOSED,
                ProcurementRequest.Status.CANCELLED,
            ],
            ProcurementRequest.Status.CLOSED: [],
            ProcurementRequest.Status.CANCELLED: [],
        }

        if value not in allowed_transitions[current_status]:
            raise serializers.ValidationError(
                f"Cannot change status from {current_status} to {value}."
            )

        return value
