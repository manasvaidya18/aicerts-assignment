"""
product/serializers.py
Serializer for Product model with validation rules.
"""
from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    """
    Serializer for the Product Master Model.
    
    Handles serialization of Product instances to JSON and validation of 
    incoming data for creation and updates.
    
    Key Validations:
      - `name`: Required, non-blank.
      - `code`: Required, non-blank, and automatically converted to UPPERCASE.
      - `code` Uniqueness: Enforced at the database level and surfaced here.
    """

    class Meta:
        model = Product
        # Include all relevant fields for API interaction
        fields = ["id", "name", "code", "description", "is_active", "created_at", "updated_at"]
        
        # System-managed fields are read-only to prevent tampering
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_name(self, value):
        """
        Field-level validation for `name`.
        Ensures the product name isn't just whitespace.
        """
        if not value.strip():
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate_code(self, value):
        """
        Field-level validation for `code`.
        Ensures the code isn't blank and normalizes it to UPPERCASE.
        """
        if not value.strip():
            raise serializers.ValidationError("Code cannot be blank.")
        return value.upper()
