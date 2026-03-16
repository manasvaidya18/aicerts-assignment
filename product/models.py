"""
product/models.py
Defines the Product master model.
"""
from django.db import models
from common.models import TimeStampedModel


class Product(TimeStampedModel):
    """
    Represents a Product entity in the system.
    
    Products are core master entities that can be mapped to Vendors.
    They inherit audit fields and soft-delete functionality from `TimeStampedModel`.
    
    Attributes:
        name (str): The display name of the product.
        code (str): A unique, uppercase identifier for the product.
                    Used for internal tracking and integration.
        description (str): Detailed information about the product software or service.
    """
    name = models.CharField(
        max_length=255,
        help_text="Name of the product (e.g. 'Cloud CRM')."
    )
    
    code = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Unique product code (e.g. 'CRM01')."
    )
    
    description = models.TextField(
        blank=True, 
        default="",
        help_text="Optional description of product features and capabilities."
    )

    class Meta:
        # Default ordering by name for consistent API lists
        ordering = ["name"]

    def __str__(self):
        """String representation of the Product, showing the name and unique code."""
        return f"{self.name} ({self.code})"
