"""
product/views.py
APIView-based views for Product CRUD operations.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Product
from .serializers import ProductSerializer
from common.utils import get_object_or_404_response


class ProductListCreateAPIView(APIView):
    """
    API View to handle Listing and Creation of Products.
    
    Adheres to the project constraint of using only APIView.
    Provides filtering by 'is_active' and 'vendor_id' (via mapping).
    """

    @swagger_auto_schema(
        operation_summary="List all products with optional filtering",
        operation_description=(
            "Retrieves a list of all products. Supports filtering by active status "
            "and by vendor proximity via mapping."
        ),
        manual_parameters=[
            openapi.Parameter(
                "is_active", openapi.IN_QUERY,
                description="Filter by active status (true/false)",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                "vendor_id", openapi.IN_QUERY,
                description="Filter products linked to this vendor ID via VendorProductMapping",
                type=openapi.TYPE_INTEGER,
            ),
        ],
        responses={200: ProductSerializer(many=True)},
    )
    def get(self, request):
        """
        Handle GET: List products.
        Can filter by is_active or by vendor_id (via related mapping).
        """
        queryset = Product.objects.all()
        is_active = request.query_params.get("is_active")
        vendor_id = request.query_params.get("vendor_id")

        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == "true")
        if vendor_id is not None:
            # Filter products that have an active mapping to the specified vendor
            queryset = queryset.filter(
                vendorproductmapping__vendor_id=vendor_id,
                vendorproductmapping__is_active=True,
            )
        serializer = ProductSerializer(queryset.distinct(), many=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Create a new product",
        operation_description="Accepts product data and creates a new master record.",
        request_body=ProductSerializer,
        responses={201: ProductSerializer, 400: "Validation error"},
    )
    def post(self, request):
        """Handle POST: Create a new product instance."""
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductRetrieveUpdateDestroyAPIView(APIView):
    """
    API View for single Product operations: Retrieve, Update, and Soft-Delete.
    """

    @swagger_auto_schema(
        operation_summary="Retrieve a product", 
        operation_description="Fetch details of a single product by PK.",
        responses={200: ProductSerializer, 404: "Product not found"}
    )
    def get(self, request, pk):
        """Retrieve a product by primary key."""
        product = get_object_or_404_response(Product, pk=pk)
        return Response(ProductSerializer(product).data)

    @swagger_auto_schema(
        operation_summary="Full update of a product", 
        operation_description="Replaces the entire product record.",
        request_body=ProductSerializer,
        responses={200: ProductSerializer, 400: "Validation error", 404: "Not found"}
    )
    def put(self, request, pk):
        """Handle PUT: Complete update of a product."""
        product = get_object_or_404_response(Product, pk=pk)
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update of a product", 
        operation_description="Updates provided fields of a product.",
        request_body=ProductSerializer,
        responses={200: ProductSerializer, 400: "Validation error", 404: "Not found"}
    )
    def patch(self, request, pk):
        """Handle PATCH: Partial update using serializer partial=True."""
        product = get_object_or_404_response(Product, pk=pk)
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft-delete a product", 
        operation_description="Sets is_active to False on the product.",
        responses={200: "Deactivated", 404: "Not found"}
    )
    def delete(self, request, pk):
        """Handle DELETE: Perform soft-deletion by flagging is_active=False."""
        product = get_object_or_404_response(Product, pk=pk)
        product.is_active = False
        product.save()
        return Response({"detail": "Product deactivated."})
