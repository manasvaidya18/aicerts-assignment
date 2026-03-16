"""
certification/urls.py
URL patterns for the Certification application.
"""
from django.urls import path
from .views import CertificationListCreateAPIView, CertificationRetrieveUpdateDestroyAPIView

urlpatterns = [
    # Paths for listing all certifications or creating a new one
    path("", CertificationListCreateAPIView.as_view(), name="certification-list-create"),
    
    # Paths for detailed object operations (Retrieve, Update, Delete)
    path("<int:pk>/", CertificationRetrieveUpdateDestroyAPIView.as_view(), name="certification-detail"),
]
