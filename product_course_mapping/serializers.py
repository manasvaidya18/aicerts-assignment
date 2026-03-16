"""
product_course_mapping/serializers.py
Serializer for ProductCourseMapping with nested details and complex validation.
"""
from rest_framework import serializers
from product.serializers import ProductSerializer
from course.serializers import CourseSerializer
from .models import ProductCourseMapping


class ProductCourseMappingSerializer(serializers.ModelSerializer):
    """
    Serializer for the Product-Course Mapping relationship.
    
    Handles serialization of mapping instances. Includes nested object details
    for GET requests while accepting PKs for write operations.
    
    Validations:
      - Prevents duplicate product-course links.
      - Ensures only one course is marked as primary per product.
    """
    # Read-only details to enrich API output
    product_detail = ProductSerializer(source="product", read_only=True)
    course_detail = CourseSerializer(source="course", read_only=True)

    class Meta:
        model = ProductCourseMapping
        fields = [
            "id", "product", "course", "primary_mapping", "is_active",
            "created_at", "updated_at",
            "product_detail", "course_detail",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "product_detail", "course_detail"]

    def validate(self, data):
        """Object-level validation to enforce mapping business rules."""
        product = data.get("product") or (self.instance.product if self.instance else None)
        course = data.get("course") or (self.instance.course if self.instance else None)
        primary = data.get("primary_mapping", self.instance.primary_mapping if self.instance else False)

        # 1. Duplicate pair check
        qs = ProductCourseMapping.objects.filter(product=product, course=course)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A mapping for this product-course pair already exists.")

        # 2. Single primary per product check
        if primary:
            primary_qs = ProductCourseMapping.objects.filter(product=product, primary_mapping=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "A primary mapping for this product already exists. Only one primary mapping is allowed per product."
                )
        return data
