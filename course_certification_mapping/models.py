"""
course_certification_mapping/models.py
Defines the mapping between Courses and Certifications.

This model manages the final stage of the hierarchy, where courses are 
linked to the professional certifications they grant.
"""
from django.db import models
from django.db.models import Q, UniqueConstraint
from common.models import TimeStampedModel
from course.models import Course
from certification.models import Certification


class CourseCertificationMapping(TimeStampedModel):
    """
    Model representing a link between a Course and a Certification.
    
    Business Rules:
      - Duplicate pairs (same course and same certification) are prohibited.
      - Each course can have at most ONE 'primary' certification mapping.
    """
    course = models.ForeignKey(
        Course, 
        on_delete=models.CASCADE, 
        related_name="coursecertificationmapping",
        help_text="The course leading to the certification."
    )
    certification = models.ForeignKey(
        Certification, 
        on_delete=models.CASCADE, 
        related_name="coursecertificationmapping",
        help_text="The certification awarded for the course."
    )
    primary_mapping = models.BooleanField(
        default=False,
        help_text="Mark as True if this is the primary certification for this course."
    )

    class Meta:
        constraints = [
            # Prevent duplicate (course, certification) pairs
            UniqueConstraint(
                fields=["course", "certification"], 
                name="unique_course_certification"
            ),
            # Enforce single primary mapping per course using a partial index
            UniqueConstraint(
                fields=["course"],
                condition=Q(primary_mapping=True),
                name="unique_primary_course_certification",
            ),
        ]

    def __str__(self):
        """String representation of the mapping relationship."""
        return f"{self.course} -> {self.certification} (primary={self.primary_mapping})"
