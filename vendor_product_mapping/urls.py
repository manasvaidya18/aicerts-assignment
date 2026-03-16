"""
vendor_product_mapping/urls.py
URL patterns for the Vendor-Product mapping application.
"""
from django.urls import path
from .views import VendorProductMappingListCreateAPIView, VendorProductMappingRetrieveUpdateDestroyAPIView

urlpatterns = [
    # Path for listing or creating mappings
    path("", VendorProductMappingListCreateAPIView.as_view(), name="vendor-product-mapping-list-create"),
    
    # Path for detailed mapping operations
    path("<int:pk>/", VendorProductMappingRetrieveUpdateDestroyAPIView.as_view(), name="vendor-product-mapping-detail"),
]
