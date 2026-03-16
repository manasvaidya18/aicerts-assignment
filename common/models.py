"""
common/models.py
Shared abstract base model providing timestamp and active-state fields
for all master and mapping models in this project.
"""
from django.db import models


class TimeStampedModel(models.Model):
    """
    Abstract base model that provides common fields for all entities in the system.
    
    This ensures consistency across the entire database schema by standardizing:
    1. Soft deletion (`is_active`): Instead of permanently deleting records, we flag them as inactive.
       This preserves historical data and referential integrity (e.g., if a vendor is deactivated,
       we don't lose the record of their past products).
    2. Audit trailing (`created_at`, `updated_at`): Automatically tracks when records are created
       and last modified, which is crucial for compliance and debugging.
       
    Usage:
        class MyModel(TimeStampedModel):
            # MyModel inherits is_active, created_at, updated_at
            name = models.CharField(...)
    """
    
    # Soft-delete flag. True by default. When a DELETE request is processed, 
    # instead of `Model.delete()`, we set `is_active = False`.
    is_active = models.BooleanField(
        default=True,
        help_text="Designates whether this record should be treated as active. Unselect this instead of deleting records."
    )
    
    # Automatically populated timestamp when the record is first created in the DB.
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the record was created."
    )
    
    # Automatically updated timestamp whenever the model's `save()` method is called.
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the record was last modified."
    )

    class Meta:
        # Declaring this class as abstract ensures Django does not create a dedicated 
        # database table for TimeStampedModel. Instead, these fields are injected 
        # into the database tables of the child classes (Vendor, Product, etc.).
        abstract = True
