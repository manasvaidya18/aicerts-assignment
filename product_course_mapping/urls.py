"""
product_course_mapping/urls.py
URL patterns for the Product-Course mapping application.
"""
from django.urls import path
from .views import ProductCourseMappingListCreateAPIView, ProductCourseMappingRetrieveUpdateDestroyAPIView

urlpatterns = [
    # Path for listing or creating mappings
    path("", ProductCourseMappingListCreateAPIView.as_view(), name="product-course-mapping-list-create"),
    
    # Path for detailed mapping operations
    path("<int:pk>/", ProductCourseMappingRetrieveUpdateDestroyAPIView.as_view(), name="product-course-mapping-detail"),
]
