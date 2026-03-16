"""
certification/serializers.py
Serializer for Certification model with validation rules.
"""
from rest_framework import serializers
from .models import Certification


class CertificationSerializer(serializers.ModelSerializer):
    """
    Serializer for the Certification Master Model.
    
    Handles the conversion of Certification instances to JSON and validates 
    incoming payloads for creation and update requests.
    
    Validations:
      - Ensures name and code are provided and non-empty.
      - Automatically converts code to UPPERCASE.
    """

    class Meta:
        model = Certification
        fields = ["id", "name", "code", "description", "is_active", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_name(self, value):
        """Field-level validation for name."""
        if not value.strip():
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate_code(self, value):
        """Field-level validation for code, normalized to uppercase."""
        if not value.strip():
            raise serializers.ValidationError("Code cannot be blank.")
        return value.upper()
