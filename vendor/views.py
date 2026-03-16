"""
vendor/views.py
APIView-based views for Vendor CRUD operations.
Uses only APIView (no ViewSets, GenericAPIView, or mixins).
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Vendor
from .serializers import VendorSerializer
from common.utils import get_object_or_404_response


class VendorListCreateAPIView(APIView):
    """
    API View to handle Listing and Creation of Vendors.
    
    This view uses standard DRF APIView to manage GET and POST methods manually,
    satisfying the requirement to avoid ViewSets or Generic Views.
    
    Path: GET  /api/vendors/
          POST /api/vendors/
    """

    @swagger_auto_schema(
        operation_summary="List all vendors with optional filtering",
        operation_description=(
            "Retrieves a list of all vendor records from the database. "
            "Includes support for server-side filtering via query parameters."
        ),
        manual_parameters=[
            openapi.Parameter(
                "is_active", openapi.IN_QUERY,
                description="Filter by active status (true/false)",
                type=openapi.TYPE_BOOLEAN,
            ),
        ],
        responses={200: VendorSerializer(many=True)},
    )
    def get(self, request):
        """
        Handle GET requests: Retrieve a collection of vendors.
        
        Logic:
        1. Fetch all vendors from the DB.
        2. Check for 'is_active' filter in query parameters.
        3. Serialize the filtered queryset.
        4. Return 200 OK with the JSON data.
        """
        queryset = Vendor.objects.all()
        is_active = request.query_params.get("is_active")
        
        if is_active is not None:
            # Convert string param to boolean logic
            queryset = queryset.filter(is_active=is_active.lower() == "true")
            
        serializer = VendorSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a new vendor",
        operation_description=(
            "Accepts vendor details and creates a new master record. "
            "Enforces uniqueness on the 'code' field."
        ),
        request_body=VendorSerializer,
        responses={
            201: VendorSerializer,
            400: "Validation error (e.g. duplicate code or missing fields)",
        },
    )
    def post(self, request):
        """
        Handle POST requests: Create a new vendor instance.
        
        Logic:
        1. Instantiate the serializer with the request payload.
        2. Perform validation (calls serializer.is_valid()).
        3. Save the new instance to the DB.
        4. Return 201 Created with the saved record.
        """
        serializer = VendorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        # Return 400 if validation (like unique code) fails
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VendorRetrieveUpdateDestroyAPIView(APIView):
    """
    API View to handle Individual Vendor operations: Retrieve, Update, and Soft-Delete.
    
    Path: GET    /api/vendors/<pk>/
          PUT    /api/vendors/<pk>/
          PATCH  /api/vendors/<pk>/
          DELETE /api/vendors/<pk>/
    """

    @swagger_auto_schema(
        operation_summary="Retrieve a specific vendor",
        operation_description="Fetches full details of a single vendor by its primary key.",
        responses={200: VendorSerializer, 404: "Vendor not found"},
    )
    def get(self, request, pk):
        """Retrieve a single vendor by PK. Raises 404 via helper if ID doesn't exist."""
        vendor = get_object_or_404_response(Vendor, pk=pk)
        serializer = VendorSerializer(vendor)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_summary="Full update of a vendor",
        operation_description="Replaces the entire vendor record with new data. All required fields must be sent.",
        request_body=VendorSerializer,
        responses={200: VendorSerializer, 400: "Validation error", 404: "Not found"},
    )
    def put(self, request, pk):
        """Handle PUT: Complete update of a vendor."""
        vendor = get_object_or_404_response(Vendor, pk=pk)
        serializer = VendorSerializer(vendor, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update of a vendor",
        operation_description="Updates only the specific fields provided in the request payload.",
        request_body=VendorSerializer,
        responses={200: VendorSerializer, 400: "Validation error", 404: "Not found"},
    )
    def patch(self, request, pk):
        """Handle PATCH: Partial update using `partial=True` in the serializer."""
        vendor = get_object_or_404_response(Vendor, pk=pk)
        serializer = VendorSerializer(vendor, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft-delete a vendor",
        operation_description=(
            "Deactivates a vendor by setting its 'is_active' flag to False. "
            "Data is preserved in the database for historical integrity."
        ),
        responses={200: "Successfully deactivated", 404: "Not found"},
    )
    def delete(self, request, pk):
        """
        Handle DELETE: Implementation of Soft Delete.
        Instead of removing the row from the table, we simply flip the active flag.
        """
        vendor = get_object_or_404_response(Vendor, pk=pk)
        vendor.is_active = False
        vendor.save()
        return Response({"detail": "Vendor deactivated."}, status=status.HTTP_200_OK)

