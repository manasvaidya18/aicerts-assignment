"""
course_certification_mapping/views.py
APIView-based views for CourseCertificationMapping CRUD.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import CourseCertificationMapping
from .serializers import CourseCertificationMappingSerializer
from common.utils import get_object_or_404_response


class CourseCertificationMappingListCreateAPIView(APIView):
    """
    API View to handle Listing and Creation of Course-Certification mappings.
    
    Adheres to the project constraint of using only APIView.
    Supports filtering by 'course_id', 'certification_id', and 'is_active'.
    """

    @swagger_auto_schema(
        operation_summary="List course-certification mappings",
        operation_description="Retrieves a list of mappings between courses and certifications.",
        manual_parameters=[
            openapi.Parameter("course_id", openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                              description="Filter by course ID"),
            openapi.Parameter("certification_id", openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                              description="Filter by certification ID"),
            openapi.Parameter("is_active", openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN,
                              description="Filter by active status"),
        ],
        responses={200: CourseCertificationMappingSerializer(many=True)},
    )
    def get(self, request):
        """Handle GET: List mappings with optional filters."""
        qs = CourseCertificationMapping.objects.all()
        course_id = request.query_params.get("course_id")
        certification_id = request.query_params.get("certification_id")
        is_active = request.query_params.get("is_active")
        
        if course_id:
            qs = qs.filter(course_id=course_id)
        if certification_id:
            qs = qs.filter(certification_id=certification_id)
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")
            
        return Response(CourseCertificationMappingSerializer(qs, many=True).data)

    @swagger_auto_schema(
        operation_summary="Create a course-certification mapping",
        operation_description="Creates a relationship record between a course and a certification.",
        request_body=CourseCertificationMappingSerializer,
        responses={201: CourseCertificationMappingSerializer, 400: "Validation error"},
    )
    def post(self, request):
        """Handle POST: Create a new mapping instance."""
        serializer = CourseCertificationMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CourseCertificationMappingRetrieveUpdateDestroyAPIView(APIView):
    """
    API View for single CourseCertificationMapping operations: Retrieve, Update, and Soft-Delete.
    """

    @swagger_auto_schema(
        operation_summary="Retrieve a course-certification mapping",
        operation_description="Fetch details of a specific mapping record.",
        responses={200: CourseCertificationMappingSerializer, 404: "Mapping not found"}
    )
    def get(self, request, pk):
        """Retrieve a specific mapping."""
        obj = get_object_or_404_response(CourseCertificationMapping, pk=pk)
        return Response(CourseCertificationMappingSerializer(obj).data)

    @swagger_auto_schema(
        operation_summary="Full update of a course-certification mapping",
        operation_description="Replaces the entire mapping record.",
        request_body=CourseCertificationMappingSerializer,
        responses={200: CourseCertificationMappingSerializer, 400: "Validation error", 404: "Not found"}
    )
    def put(self, request, pk):
        """Handle PUT: Complete update of a mapping."""
        obj = get_object_or_404_response(CourseCertificationMapping, pk=pk)
        serializer = CourseCertificationMappingSerializer(obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update of a course-certification mapping",
        operation_description="Updates specific fields of a mapping.",
        request_body=CourseCertificationMappingSerializer,
        responses={200: CourseCertificationMappingSerializer, 400: "Validation error", 404: "Not found"}
    )
    def patch(self, request, pk):
        """Handle PATCH: Partial update using serializer partial=True."""
        obj = get_object_or_404_response(CourseCertificationMapping, pk=pk)
        serializer = CourseCertificationMappingSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft-delete a course-certification mapping",
        operation_description="Flag a mapping as inactive.",
        responses={200: "Deactivated", 404: "Not found"}
    )
    def delete(self, request, pk):
        """Handle DELETE: Perform soft-deletion."""
        obj = get_object_or_404_response(CourseCertificationMapping, pk=pk)
        obj.is_active = False
        obj.save()
        return Response({"detail": "Mapping deactivated."})
