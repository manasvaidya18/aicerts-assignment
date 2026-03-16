"""
product_course_mapping/views.py
APIView-based views for ProductCourseMapping CRUD.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import ProductCourseMapping
from .serializers import ProductCourseMappingSerializer
from common.utils import get_object_or_404_response


class ProductCourseMappingListCreateAPIView(APIView):
    """
    API View to handle Listing and Creation of Product-Course mappings.
    
    Adheres to the project constraint of using only APIView.
    Supports filtering by 'product_id', 'course_id', and 'is_active'.
    """

    @swagger_auto_schema(
        operation_summary="List product-course mappings",
        operation_description="Retrieves a list of mappings between products and courses.",
        manual_parameters=[
            openapi.Parameter("product_id", openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                              description="Filter by product ID"),
            openapi.Parameter("course_id", openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                              description="Filter by course ID"),
            openapi.Parameter("is_active", openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN,
                              description="Filter by active status"),
        ],
        responses={200: ProductCourseMappingSerializer(many=True)},
    )
    def get(self, request):
        """Handle GET: List mappings with optional filters."""
        qs = ProductCourseMapping.objects.all()
        product_id = request.query_params.get("product_id")
        course_id = request.query_params.get("course_id")
        is_active = request.query_params.get("is_active")
        
        if product_id:
            qs = qs.filter(product_id=product_id)
        if course_id:
            qs = qs.filter(course_id=course_id)
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")
            
        return Response(ProductCourseMappingSerializer(qs, many=True).data)

    @swagger_auto_schema(
        operation_summary="Create a product-course mapping",
        operation_description="Creates a relationship record between a product and a course.",
        request_body=ProductCourseMappingSerializer,
        responses={201: ProductCourseMappingSerializer, 400: "Validation error"},
    )
    def post(self, request):
        """Handle POST: Create a new mapping instance."""
        serializer = ProductCourseMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductCourseMappingRetrieveUpdateDestroyAPIView(APIView):
    """
    API View for single ProductCourseMapping operations: Retrieve, Update, and Soft-Delete.
    """

    @swagger_auto_schema(
        operation_summary="Retrieve a product-course mapping",
        operation_description="Fetch details of a specific mapping record.",
        responses={200: ProductCourseMappingSerializer, 404: "Mapping not found"}
    )
    def get(self, request, pk):
        """Retrieve a specific mapping."""
        obj = get_object_or_404_response(ProductCourseMapping, pk=pk)
        return Response(ProductCourseMappingSerializer(obj).data)

    @swagger_auto_schema(
        operation_summary="Full update of a product-course mapping",
        operation_description="Replaces the entire mapping record.",
        request_body=ProductCourseMappingSerializer,
        responses={200: ProductCourseMappingSerializer, 400: "Validation error", 404: "Not found"}
    )
    def put(self, request, pk):
        """Handle PUT: Complete update of a mapping."""
        obj = get_object_or_404_response(ProductCourseMapping, pk=pk)
        serializer = ProductCourseMappingSerializer(obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update of a product-course mapping",
        operation_description="Updates specific fields of a mapping.",
        request_body=ProductCourseMappingSerializer,
        responses={200: ProductCourseMappingSerializer, 400: "Validation error", 404: "Not found"}
    )
    def patch(self, request, pk):
        """Handle PATCH: Partial update using serializer partial=True."""
        obj = get_object_or_404_response(ProductCourseMapping, pk=pk)
        serializer = ProductCourseMappingSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft-delete a product-course mapping",
        operation_description="Flag a mapping as inactive.",
        responses={200: "Deactivated", 404: "Not found"}
    )
    def delete(self, request, pk):
        """Handle DELETE: Perform soft-deletion."""
        obj = get_object_or_404_response(ProductCourseMapping, pk=pk)
        obj.is_active = False
        obj.save()
        return Response({"detail": "Mapping deactivated."})
