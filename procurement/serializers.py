from rest_framework import serializers
from .models import (
    ProcurementRequest,
    ProcurementRequestItem,
    SupplierQuotation,
    SupplierQuotationItem,
)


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


# class SupplierQuotationItemSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = SupplierQuotationItem
#         fields = [
#             "quotation",
#             "procurement_request_item",
#             "offered_quantity",
#             "unit_price",
#             "remarks",
#         ]
#         read_only_fields = ["quotation"]

#     def validate(self, attrs):
#         if attrs.get("unit_price") < 0:
#             raise serializers.ValidationError("Price must be greater than zero.")

#         if attrs.get("offered_quantity") < 0:
#             raise serializers.ValidationError("Quantity must be greater than zero.")
#         return attrs


# class SupplierQuotationSerializer(serializers.ModelSerializer):
#     items = SupplierQuotationItemSerializer(many=True)

#     class Meta:
#         model = SupplierQuotation
#         fields = [
#             "id",
#             "procurement_request",
#             "supplier",
#             "status",
#             "delivery_days",
#             "valid_until",
#             "remarks",
#             "created_at",
#             "updated_at",
#             "items",
#         ]
#         read_only_fields = [
#             "id",
#             "supplier",
#             "status",
#             "created_at",
#             "updated_at",
#             "procurement_request",
#         ]

#     def validate(self, attrs):
#         procurement_request = self.context["procurement_request"]
#         submitted_items = attrs.get("items", [])

#         original_item_ids = set(
#             ProcurementRequestItem.objects.filter(
#                 procurement_request=procurement_request
#             ).values_list("id", flat=True)
#         )
#         submitted_item_ids = [
#             item["procurement_request_item"].id for item in submitted_items
#         ]

#         if not set(submitted_item_ids).issubset(original_item_ids):
#             raise serializers.ValidationError(
#                 "This item does not belong to this procurement request."
#             )
#         if len(submitted_item_ids) != len(set(submitted_item_ids)):
#             raise serializers.ValidationError("Duplicate items are not allowed.")
#         if set(submitted_item_ids) != original_item_ids:
#             raise serializers.ValidationError(
#                 "You must quote for every requested item."
#             )

#         return attrs

#     def validate(self, attrs):

#         procurement_request = self.context["procurement_request"]

#         # Check procurement request status
#         if procurement_request.status != ProcurementRequest.Status.PUBLISHED:
#             raise serializers.ValidationError(
#                 "Quotation can only be submitted for published requests."
#             )

#         return attrs


from rest_framework import serializers
from django.db import transaction


class SupplierQuotationItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = SupplierQuotationItem

        fields = [
            "quotation",
            "procurement_request_item",
            "offered_quantity",
            "unit_price",
            "remarks",
        ]

        read_only_fields = [
            "quotation",
        ]

    # Validate individual quotation items
    def validate(self, attrs):

        if attrs["unit_price"] <= 0:
            raise serializers.ValidationError("Price must be greater than zero.")

        if attrs["offered_quantity"] <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")

        return attrs


class SupplierQuotationSerializer(serializers.ModelSerializer):

    items = SupplierQuotationItemSerializer(many=True)

    class Meta:
        model = SupplierQuotation

        fields = [
            "id",
            "procurement_request",
            "supplier",
            "status",
            "delivery_days",
            "valid_until",
            "remarks",
            "created_at",
            "updated_at",
            "items",
        ]

        read_only_fields = [
            "id",
            "procurement_request",
            "supplier",
            "status",
            "created_at",
            "updated_at",
        ]

    # Validate quotation and its submitted items
    def validate(self, attrs):

        procurement_request = self.context["procurement_request"]

        submitted_items = attrs.get("items", [])

        # 1. Check procurement request status
        if procurement_request.status != ProcurementRequest.Status.PUBLISHED:
            raise serializers.ValidationError(
                "Quotation can only be submitted for published requests."
            )

        # 2.  check whether this submitted quotation exits or not
        supplier = self.context["request"].user.supplier_profile

        existing_quotation = (
            SupplierQuotation.objects.filter(
                procurement_request=procurement_request, supplier=supplier
            )
            .exclude(status=SupplierQuotation.Status.WITHDRAWN)
            .exists()
        )

        if existing_quotation:
            raise serializers.ValidationError(
                "You have already submitted a quotation for this request."
            )

        # 3. Get original items belonging to this request
        original_item_ids = set(
            ProcurementRequestItem.objects.filter(
                procurement_request=procurement_request
            ).values_list("id", flat=True)
        )

        # 4. Get submitted item IDs
        submitted_item_ids = [
            item["procurement_request_item"].id for item in submitted_items
        ]

        # 5. Check whether submitted items belong to this request
        if not set(submitted_item_ids).issubset(original_item_ids):
            raise serializers.ValidationError(
                "This item does not belong to this procurement request."
            )

        # 6. Check duplicate items
        if len(submitted_item_ids) != len(set(submitted_item_ids)):
            raise serializers.ValidationError("Duplicate items are not allowed.")

        # 7. Check whether all original items are included
        if set(submitted_item_ids) != original_item_ids:
            raise serializers.ValidationError(
                "You must quote for every requested item."
            )

        return attrs

    # Save quotation and nested quotation items
    def create(self, validated_data):

        # 1. Extract nested items
        items_data = validated_data.pop("items")

        # 2. Create parent quotation and its items
        with transaction.atomic():

            quotation = SupplierQuotation.objects.create(**validated_data)

            # 3. Create each quotation item
            for item in items_data:

                SupplierQuotationItem.objects.create(quotation=quotation, **item)

        return quotation
