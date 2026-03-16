"""
certification/models.py
Defines the Certification master model.
"""
from django.db import models
from common.models import TimeStampedModel


class Certification(TimeStampedModel):
    """
    Represents a Certification entity in the system.
    
    Certifications are awarded upon completion of courses. They represent 
    the final master entity in the current entity hierarchy.
    
    Attributes:
        name (str): The display name of the certification.
        code (str): A unique, uppercase identifier for the certification.
        description (str): Detailed info about the certification requirements or status.
    """
    name = models.CharField(
        max_length=255,
        help_text="Name of the professional certification."
    )
    
    code = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Unique certification code."
    )
    
    description = models.TextField(
        blank=True, 
        default="",
        help_text="Optional description of certification scope or validity."
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        """String representation showing the certification name and code."""
        return f"{self.name} ({self.code})"
