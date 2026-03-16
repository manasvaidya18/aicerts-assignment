"""vendor/urls.py"""
"""
vendor/urls.py
URL configuration for the Vendor app.
Maps API endpoints to their corresponding APIViews.
"""
from django.urls import path
from .views import VendorListCreateAPIView, VendorRetrieveUpdateDestroyAPIView

urlpatterns = [
    # Endpoint for bulk operations: List and Create
    path("", VendorListCreateAPIView.as_view(), name="vendor-list-create"),
    
    # Endpoint for instance operations: Retrieve, Update, and Delete
    path("<int:pk>/", VendorRetrieveUpdateDestroyAPIView.as_view(), name="vendor-detail"),
]
