"""
certification/views.py
APIView-based views for Certification CRUD operations.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Certification
from .serializers import CertificationSerializer
from common.utils import get_object_or_404_response


class CertificationListCreateAPIView(APIView):
    """
    API View to handle Listing and Creation of Certifications.
    
    Adheres to the project constraint of using only APIView.
    Supports filtering by 'is_active' and 'course_id'.
    """

    @swagger_auto_schema(
        operation_summary="List certifications with optional filtering",
        operation_description=(
            "Retrieves a list of certifications. Supports filtering by active status "
            "and by parent course association."
        ),
        manual_parameters=[
            openapi.Parameter(
                "is_active", openapi.IN_QUERY,
                description="Filter by active status (true/false)",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                "course_id", openapi.IN_QUERY,
                description="Filter certifications linked to this course ID via CourseCertificationMapping",
                type=openapi.TYPE_INTEGER,
            ),
        ],
        responses={200: CertificationSerializer(many=True)},
    )
    def get(self, request):
        """Handle GET: List certifications with optional course_id and is_active filters."""
        queryset = Certification.objects.all()
        is_active = request.query_params.get("is_active")
        course_id = request.query_params.get("course_id")
        
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == "true")
        if course_id is not None:
            # Filter certifications linked to a specific course through active mappings
            queryset = queryset.filter(
                coursecertificationmapping__course_id=course_id,
                coursecertificationmapping__is_active=True,
            )
        return Response(CertificationSerializer(queryset.distinct(), many=True).data)

    @swagger_auto_schema(
        operation_summary="Create a new certification",
        operation_description="Accepts certification data and creates a new master entity record.",
        request_body=CertificationSerializer,
        responses={201: CertificationSerializer, 400: "Validation error"},
    )
    def post(self, request):
        """Handle POST: Create a new certification instance."""
        serializer = CertificationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CertificationRetrieveUpdateDestroyAPIView(APIView):
    """
    API View for single Certification operations: Retrieve, Update, and Soft-Delete.
    """

    @swagger_auto_schema(
        operation_summary="Retrieve a certification", 
        operation_description="Fetch details of a single certification by PK.",
        responses={200: CertificationSerializer, 404: "Certification not found"}
    )
    def get(self, request, pk):
        """Retrieve a specific certification instance."""
        cert = get_object_or_404_response(Certification, pk=pk)
        return Response(CertificationSerializer(cert).data)

    @swagger_auto_schema(
        operation_summary="Full update of a certification", 
        operation_description="Replaces the entire certification record.",
        request_body=CertificationSerializer,
        responses={200: CertificationSerializer, 400: "Validation error", 404: "Not found"}
    )
    def put(self, request, pk):
        """Handle PUT: Complete update of a certification."""
        cert = get_object_or_404_response(Certification, pk=pk)
        serializer = CertificationSerializer(cert, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update of a certification", 
        operation_description="Updates fields of a certification.",
        request_body=CertificationSerializer,
        responses={200: CertificationSerializer, 400: "Validation error", 404: "Not found"}
    )
    def patch(self, request, pk):
        """Handle PATCH: Partial update using serializer partial=True."""
        cert = get_object_or_404_response(Certification, pk=pk)
        serializer = CertificationSerializer(cert, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft-delete a certification", 
        operation_description="Flag a certification as inactive.",
        responses={200: "Deactivated", 404: "Not found"}
    )
    def delete(self, request, pk):
        """Handle DELETE: Perform soft-deletion."""
        cert = get_object_or_404_response(Certification, pk=pk)
        cert.is_active = False
        cert.save()
        return Response({"detail": "Certification deactivated."})
