"""
product_course_mapping/models.py
Defines the mapping between Products and Courses.

This model manages the relationship where a product contains multiple courses.
It enforces integrity rules like uniqueness and primary course constraints.
"""
from django.db import models
from django.db.models import Q, UniqueConstraint
from common.models import TimeStampedModel
from product.models import Product
from course.models import Course


class ProductCourseMapping(TimeStampedModel):
    """
    Model representing a link between a Product and a Course.
    
    Business Rules:
      - Duplicate pairs (same product and same course) are prohibited.
      - Each product can have at most ONE 'primary' course mapping.
    """
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name="productcoursemapping",
        help_text="The product that includes this course."
    )
    course = models.ForeignKey(
        Course, 
        on_delete=models.CASCADE, 
        related_name="productcoursemapping",
        help_text="The course belonging to the product."
    )
    primary_mapping = models.BooleanField(
        default=False,
        help_text="Mark as True if this is the primary course for this product."
    )

    class Meta:
        constraints = [
            # Prevent duplicate (product, course) pairs
            UniqueConstraint(
                fields=["product", "course"], 
                name="unique_product_course"
            ),
            # Enforce single primary mapping per product using a partial index
            UniqueConstraint(
                fields=["product"],
                condition=Q(primary_mapping=True),
                name="unique_primary_product_course",
            ),
        ]

    def __str__(self):
        """String representation of the mapping relationship."""
        return f"{self.product} -> {self.course} (primary={self.primary_mapping})"
