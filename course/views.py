"""
course/views.py
APIView-based views for Course CRUD operations.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Course
from .serializers import CourseSerializer
from common.utils import get_object_or_404_response


class CourseListCreateAPIView(APIView):
    """
    API View to handle Listing and Creation of Courses.
    
    Provides standard DRF GET and POST functionality.
    Supports filtering by 'is_active' and 'product_id' (linked via mapping).
    """

    @swagger_auto_schema(
        operation_summary="List all courses with optional filtering",
        operation_description=(
            "Retrieves a list of courses. Can be filtered by active status "
            "and by parent product association."
        ),
        manual_parameters=[
            openapi.Parameter(
                "is_active", openapi.IN_QUERY,
                description="Filter by active status (true/false)",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                "product_id", openapi.IN_QUERY,
                description="Filter courses linked to this product ID via ProductCourseMapping",
                type=openapi.TYPE_INTEGER,
            ),
        ],
        responses={200: CourseSerializer(many=True)},
    )
    def get(self, request):
        """Handle GET: List courses with optional product_id and is_active filters."""
        queryset = Course.objects.all()
        is_active = request.query_params.get("is_active")
        product_id = request.query_params.get("product_id")
        
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == "true")
        if product_id is not None:
            # Filter courses linked to a specific product through active mappings
            queryset = queryset.filter(
                productcoursemapping__product_id=product_id,
                productcoursemapping__is_active=True,
            )
        return Response(CourseSerializer(queryset.distinct(), many=True).data)

    @swagger_auto_schema(
        operation_summary="Create a new course",
        operation_description="Accepts course data and creates a new master entity record.",
        request_body=CourseSerializer,
        responses={201: CourseSerializer, 400: "Validation error"},
    )
    def post(self, request):
        """Handle POST: Create a new course instance."""
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CourseRetrieveUpdateDestroyAPIView(APIView):
    """
    API View for single Course operations: Retrieve, Update, and Soft-Delete.
    """

    @swagger_auto_schema(
        operation_summary="Retrieve a course", 
        operation_description="Fetch details of a single course by PK.",
        responses={200: CourseSerializer, 404: "Course not found"}
    )
    def get(self, request, pk):
        """Retrieve a specific course."""
        course = get_object_or_404_response(Course, pk=pk)
        return Response(CourseSerializer(course).data)

    @swagger_auto_schema(
        operation_summary="Full update of a course", 
        operation_description="Replaces the entire course record.",
        request_body=CourseSerializer,
        responses={200: CourseSerializer, 400: "Validation error", 404: "Not found"}
    )
    def put(self, request, pk):
        """Handle PUT: Complete update of a course."""
        course = get_object_or_404_response(Course, pk=pk)
        serializer = CourseSerializer(course, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update of a course", 
        operation_description="Updates fields of a course.",
        request_body=CourseSerializer,
        responses={200: CourseSerializer, 400: "Validation error", 404: "Not found"}
    )
    def patch(self, request, pk):
        """Handle PATCH: Partial update using serializer partial=True."""
        course = get_object_or_404_response(Course, pk=pk)
        serializer = CourseSerializer(course, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft-delete a course", 
        operation_description="Flag a course as inactive.",
        responses={200: "Deactivated", 404: "Not found"}
    )
    def delete(self, request, pk):
        """Handle DELETE: Perform soft-deletion."""
        course = get_object_or_404_response(Course, pk=pk)
        course.is_active = False
        course.save()
        return Response({"detail": "Course deactivated."})
