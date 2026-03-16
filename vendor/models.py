"""
vendor/models.py
Defines the Vendor master model.
"""
from django.db import models
from common.models import TimeStampedModel


class Vendor(TimeStampedModel):
    """
    Represents a Vendor entity in the system.
    
    A Vendor is a primary master entity. It inherits from `TimeStampedModel`,
    meaning it automatically tracks its creation time, last update time, and 
    whether it is currently active (used for soft-deletion).
    
    Attributes:
        name (str): The display name of the vendor.
        code (str): A unique, uppercase alphanumeric identifier for the vendor.
                    Must be universally unique across all vendors.
        description (str): Optional text providing more details about the vendor.
    """
    name = models.CharField(
        max_length=255,
        help_text="The full name of the vendor (e.g., 'ABC Corp')."
    )
    
    code = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Unique vendor identifier code (e.g., 'ABC01')."
    )
    
    description = models.TextField(
        blank=True, 
        default="",
        help_text="Optional description of the vendor's services or category."
    )

    class Meta:
        # Default ordering by name ensures predictably sorted list API responses
        ordering = ["name"]

    def __str__(self):
        """String representation of the Vendor, primarily for the Django admin interface and debugging."""
        return f"{self.name} ({self.code})"
