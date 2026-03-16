"""
vendor/tests.py
Comprehensive unit and integration tests for the Vendor application.

Tests cover:
  - Serializer validation (name/code constraints, uppercasing).
  - API CRUD operations (List, Create, Retrieve, Update, Soft-Delete).
  - Filtering capabilities.
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import Vendor
from .serializers import VendorSerializer


class VendorSerializerTest(TestCase):
    """
    Tests for VendorSerializer validation logic.
    Ensures business rules like unique codes and non-blank names are enforced.
    """

    def test_valid_data_passes(self):
        """Test that correct data is accepted by the serializer."""
        data = {"name": "TechVendor", "code": "TV01", "description": "A vendor", "is_active": True}
        serializer = VendorSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_code_is_uppercased(self):
        """Verify that the vendor code is automatically converted to uppercase."""
        data = {"name": "TechVendor", "code": "tv01"}
        serializer = VendorSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["code"], "TV01")

    def test_blank_name_is_rejected(self):
        """Ensure specific validation error when name is empty or just whitespace."""
        data = {"name": "   ", "code": "TV01"}
        serializer = VendorSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_blank_code_is_rejected(self):
        """Ensure specific validation error when code is empty or just whitespace."""
        data = {"name": "TechVendor", "code": "   "}
        serializer = VendorSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)

    def test_duplicate_code_is_rejected(self):
        """Confirm that uniqueness constraint on the code field is respected."""
        Vendor.objects.create(name="V1", code="DUP01")
        data = {"name": "V2", "code": "DUP01"}
        serializer = VendorSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)


class VendorAPITest(TestCase):
    """
    Integration tests for Vendor API endpoints via APIClient.
    Verifies the full request-response cycle for CRUD and filtering.
    """

    def setUp(self):
        """Initialize test client and common test data."""
        self.client = APIClient()
        self.list_url = "/api/vendors/"
        self.vendor = Vendor.objects.create(name="Existing Vendor", code="EV01")

    def detail_url(self, pk):
        """Helper to generate the detail endpoint URL for a primary key."""
        return f"/api/vendors/{pk}/"

    def test_list_vendors(self):
        """Ensure the list endpoint returns a 200 OK and data."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_by_is_active_true(self):
        """Verify that the ?is_active query parameter works correctly."""
        response = self.client.get(self.list_url, {"is_active": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertTrue(item["is_active"])

    def test_create_vendor(self):
        """Test POST request to create a new vendor."""
        data = {"name": "New Vendor", "code": "NV01", "is_active": True}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "NV01")

    def test_create_vendor_missing_name_fails(self):
        """Confirm that missing required fields return a 400 Bad Request."""
        response = self.client.post(self.list_url, {"code": "NV99"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_vendor(self):
        """Test GET request for a specific record."""
        response = self.client.get(self.detail_url(self.vendor.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], "EV01")

    def test_retrieve_nonexistent_vendor_returns_404(self):
        """Ensure 404 response is returned for missing records."""
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_updates_vendor(self):
        """Test full update via PUT request."""
        data = {"name": "Updated Vendor", "code": "EV01"}
        response = self.client.put(self.detail_url(self.vendor.pk), data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Updated Vendor")

    def test_patch_partial_update(self):
        """Test partial update via PATCH request."""
        response = self.client.patch(self.detail_url(self.vendor.pk), {"name": "Patched"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Patched")

    def test_delete_soft_deletes_vendor(self):
        """Ensure DELETE request performs a soft-delete (sets is_active=False)."""
        response = self.client.delete(self.detail_url(self.vendor.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.vendor.refresh_from_db()
        self.assertFalse(self.vendor.is_active)
