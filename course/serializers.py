"""
course/serializers.py
Serializer for Course model with validation rules.
"""
from rest_framework import serializers
from .models import Course


class CourseSerializer(serializers.ModelSerializer):
    """
    Serializer for the Course Master Model.
    
    Validates incoming course data and normalizes the 'code' field.
    
    Key Logic:
      - Validates non-blank name and code.
      - Automatically transforms code to UPPERCASE.
    """

    class Meta:
        model = Course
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
