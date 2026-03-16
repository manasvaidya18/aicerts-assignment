"""
vendor_product_mapping/serializers.py
Serializer for VendorProductMapping with nested details and complex validation.
"""
from rest_framework import serializers
from vendor.serializers import VendorSerializer
from product.serializers import ProductSerializer
from .models import VendorProductMapping


class VendorProductMappingSerializer(serializers.ModelSerializer):
    """
    Serializer for the Vendor-Product Mapping relationship.
    
    This serializer handles both the flat PK-based input for writes and 
    provides nested object details for read operations.
    
    Custom Validations:
      - Duplicate Check: Prevents creating the same vendor-product link twice.
      - Primary Constraint: Ensures only one mapping for a vendor is marked as primary.
    """
    # Read-only nested details to enrich the API response
    vendor_detail = VendorSerializer(source="vendor", read_only=True)
    product_detail = ProductSerializer(source="product", read_only=True)

    class Meta:
        model = VendorProductMapping
        fields = [
            "id", "vendor", "product", "primary_mapping", "is_active",
            "created_at", "updated_at",
            "vendor_detail", "product_detail",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "vendor_detail", "product_detail"]

    def validate(self, data):
        """
        Object-level validation to enforce business rules.
        
        Logic handles both Create (new data) and Update (merged with instance data).
        """
        # Resolve vendor and product from either data or existing instance
        vendor = data.get("vendor") or (self.instance.vendor if self.instance else None)
        product = data.get("product") or (self.instance.product if self.instance else None)
        primary = data.get("primary_mapping", self.instance.primary_mapping if self.instance else False)

        # 1. Duplicate pair check
        qs = VendorProductMapping.objects.filter(vendor=vendor, product=product)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A mapping for this vendor-product pair already exists.")

        # 2. Single primary mapping per vendor check
        if primary:
            primary_qs = VendorProductMapping.objects.filter(vendor=vendor, primary_mapping=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "A primary mapping for this vendor already exists. Only one primary mapping is allowed per vendor."
                )
        
        return data
