"""
course/models.py
Defines the Course master model.
"""
from django.db import models
from common.models import TimeStampedModel


class Course(TimeStampedModel):
    """
    Represents a Course entity in the system.
    
    Courses represent educational units that can be mapped to Products and 
    contain Certifications.
    
    Attributes:
        name (str): The display name of the course.
        code (str): A unique, uppercase identifier for the course.
        description (str): Detailed info about the course syllabus or objectives.
    """
    name = models.CharField(
        max_length=255,
        help_text="The name of the educational course."
    )
    
    code = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Unique course identifier code."
    )
    
    description = models.TextField(
        blank=True, 
        default="",
        help_text="Optional description of course content or syllabus."
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        """Return the course name and code for string representation."""
        return f"{self.name} ({self.code})"
