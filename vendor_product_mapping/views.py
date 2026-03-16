"""
vendor_product_mapping/views.py
APIView-based views for VendorProductMapping CRUD.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import VendorProductMapping
from .serializers import VendorProductMappingSerializer
from common.utils import get_object_or_404_response


class VendorProductMappingListCreateAPIView(APIView):
    """
    API View to handle Listing and Creation of Vendor-Product mappings.
    
    Supports filtering by 'vendor_id', 'product_id', and 'is_active'.
    Adheres to the project constraint of using only APIView.
    """

    @swagger_auto_schema(
        operation_summary="List vendor-product mappings",
        operation_description="Retrieves a list of mappings between vendors and products.",
        manual_parameters=[
            openapi.Parameter("vendor_id", openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                              description="Filter by vendor ID"),
            openapi.Parameter("product_id", openapi.IN_QUERY, type=openapi.TYPE_INTEGER,
                              description="Filter by product ID"),
            openapi.Parameter("is_active", openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN,
                              description="Filter by active status"),
        ],
        responses={200: VendorProductMappingSerializer(many=True)},
    )
    def get(self, request):
        """Handle GET: List mappings with optional filters."""
        qs = VendorProductMapping.objects.all()
        vendor_id = request.query_params.get("vendor_id")
        product_id = request.query_params.get("product_id")
        is_active = request.query_params.get("is_active")
        
        if vendor_id:
            qs = qs.filter(vendor_id=vendor_id)
        if product_id:
            qs = qs.filter(product_id=product_id)
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")
            
        return Response(VendorProductMappingSerializer(qs, many=True).data)

    @swagger_auto_schema(
        operation_summary="Create a vendor-product mapping",
        operation_description="Creates a relationship record between a vendor and a product.",
        request_body=VendorProductMappingSerializer,
        responses={201: VendorProductMappingSerializer, 400: "Validation error"},
    )
    def post(self, request):
        """Handle POST: Create a new mapping instance."""
        serializer = VendorProductMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VendorProductMappingRetrieveUpdateDestroyAPIView(APIView):
    """
    API View for single VendorProductMapping operations: Retrieve, Update, and Soft-Delete.
    """

    @swagger_auto_schema(
        operation_summary="Retrieve a vendor-product mapping",
        operation_description="Fetch details of a specific mapping record.",
        responses={200: VendorProductMappingSerializer, 404: "Mapping not found"}
    )
    def get(self, request, pk):
        """Retrieve a specific mapping."""
        obj = get_object_or_404_response(VendorProductMapping, pk=pk)
        return Response(VendorProductMappingSerializer(obj).data)

    @swagger_auto_schema(
        operation_summary="Full update of a vendor-product mapping",
        operation_description="Replaces the entire mapping record.",
        request_body=VendorProductMappingSerializer,
        responses={200: VendorProductMappingSerializer, 400: "Validation error", 404: "Not found"}
    )
    def put(self, request, pk):
        """Handle PUT: Complete update of a mapping."""
        obj = get_object_or_404_response(VendorProductMapping, pk=pk)
        serializer = VendorProductMappingSerializer(obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update of a vendor-product mapping",
        operation_description="Updates specific fields of a mapping.",
        request_body=VendorProductMappingSerializer,
        responses={200: VendorProductMappingSerializer, 400: "Validation error", 404: "Not found"}
    )
    def patch(self, request, pk):
        """Handle PATCH: Partial update using serializer partial=True."""
        obj = get_object_or_404_response(VendorProductMapping, pk=pk)
        serializer = VendorProductMappingSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft-delete a vendor-product mapping",
        operation_description="Flag a mapping as inactive.",
        responses={200: "Deactivated", 404: "Not found"}
    )
    def delete(self, request, pk):
        """Handle DELETE: Perform soft-deletion."""
        obj = get_object_or_404_response(VendorProductMapping, pk=pk)
        obj.is_active = False
        obj.save()
        return Response({"detail": "Mapping deactivated."})
