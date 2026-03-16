"""
course/urls.py
URL patterns for the Course application.
"""
from django.urls import path
from .views import CourseListCreateAPIView, CourseRetrieveUpdateDestroyAPIView

urlpatterns = [
    # Paths for listing all courses or creating a new one
    path("", CourseListCreateAPIView.as_view(), name="course-list-create"),
    
    # Paths for detailed object operations (Retrieve, Update, Delete)
    path("<int:pk>/", CourseRetrieveUpdateDestroyAPIView.as_view(), name="course-detail"),
]
