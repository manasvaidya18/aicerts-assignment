"""
course_certification_mapping/urls.py
URL patterns for the Course-Certification mapping application.
"""
from django.urls import path
from .views import CourseCertificationMappingListCreateAPIView, CourseCertificationMappingRetrieveUpdateDestroyAPIView

urlpatterns = [
    # Path for listing or creating mappings
    path("", CourseCertificationMappingListCreateAPIView.as_view(), name="course-certification-mapping-list-create"),
    
    # Path for detailed mapping operations
    path("<int:pk>/", CourseCertificationMappingRetrieveUpdateDestroyAPIView.as_view(), name="course-certification-mapping-detail"),
]
