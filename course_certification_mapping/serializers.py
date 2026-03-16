"""
course_certification_mapping/serializers.py
Serializer for CourseCertificationMapping with nested details and complex validation.
"""
from rest_framework import serializers
from course.serializers import CourseSerializer
from certification.serializers import CertificationSerializer
from .models import CourseCertificationMapping


class CourseCertificationMappingSerializer(serializers.ModelSerializer):
    """
    Serializer for the Course-Certification Mapping relationship.
    
    Handles serialization of mapping instances. Provides enriched output with
    nested course and certification details.
    
    Validations:
      - Rejects duplicate course-certification pairs.
      - Enforces the 'at most one primary certification per course' rule.
    """
    # Read-only enriched details
    course_detail = CourseSerializer(source="course", read_only=True)
    certification_detail = CertificationSerializer(source="certification", read_only=True)

    class Meta:
        model = CourseCertificationMapping
        fields = [
            "id", "course", "certification", "primary_mapping", "is_active",
            "created_at", "updated_at",
            "course_detail", "certification_detail",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "course_detail", "certification_detail"]

    def validate(self, data):
        """Object-level validation for mapping integrity."""
        course = data.get("course") or (self.instance.course if self.instance else None)
        certification = data.get("certification") or (self.instance.certification if self.instance else None)
        primary = data.get("primary_mapping", self.instance.primary_mapping if self.instance else False)

        # 1. Duplicate pair check
        qs = CourseCertificationMapping.objects.filter(course=course, certification=certification)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A mapping for this course-certification pair already exists.")

        # 2. Single primary per course check
        if primary:
            primary_qs = CourseCertificationMapping.objects.filter(course=course, primary_mapping=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "A primary mapping for this course already exists. Only one primary mapping is allowed per course."
                )
        return data
