"""
vendor/serializers.py
Serializer for Vendor model with validation rules.
"""
from rest_framework import serializers
from .models import Vendor


class VendorSerializer(serializers.ModelSerializer):
    """
    Serializer for the Vendor Master Model.
    
    This serializer handles the conversion of Vendor model instances into JSON format 
    (for API responses) and validates incoming JSON data (for API create/update requests).
    
    Key Validations Implemented:
      - `name`: Must not be blank or only whitespace.
      - `code`: Must not be blank, and is automatically converted to UPPERCASE before saving.
      - `code` Uniqueness: Handled automatically by the `ModelSerializer` introspecting the 
                           `unique=True` constraint on the Vendor model.
    """

    class Meta:
        model = Vendor
        # Expose all relevant fields to the API consumer
        fields = ["id", "name", "code", "description", "is_active", "created_at", "updated_at"]
        
        # Prevent these fields from being modified via POST/PUT/PATCH requests.
        # ID and timestamps are strictly system-managed.
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_name(self, value):
        """
        Field-level validation for `name`.
        Ensures the name isn't just an empty string or spaces.
        """
        if not value.strip():
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate_code(self, value):
        """
        Field-level validation for `code`.
        Ensures the code isn't blank, and automatically formats it to UPPERCASE
        to enforce a consistent standard across the database.
        """
        if not value.strip():
            raise serializers.ValidationError("Code cannot be blank.")
        return value.upper()
