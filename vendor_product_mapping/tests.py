"""
vendor_product_mapping/tests.py
Comprehensive unit and integration tests for the Vendor-Product mapping.

Tests cover:
  - Serializer validation (duplicate pairs, multiple primary mappings per vendor).
  - API CRUD operations (List, Create, Retrieve, Soft-Delete).
  - Filtering by vendor_id.
"""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from vendor.models import Vendor
from product.models import Product
from .models import VendorProductMapping
from .serializers import VendorProductMappingSerializer


def make_vendor(name="V", code="V01"):
    """Utility to create a Vendor instance for testing."""
    return Vendor.objects.create(name=name, code=code)


def make_product(name="P", code="P01"):
    """Utility to create a Product instance for testing."""
    return Product.objects.create(name=name, code=code)


class VendorProductMappingSerializerTest(TestCase):
    """
    Tests for VendorProductMappingSerializer validation logic.
    Ensures that mapping constraints (uniqueness and primary mapping rules) are enforced.
    """

    def setUp(self):
        """Prepare vendor and product instances for mapping tests."""
        self.vendor = make_vendor()
        self.product = make_product()

    def test_valid_mapping_passes(self):
        """Verify that a unique, valid mapping is accepted."""
        data = {"vendor": self.vendor.pk, "product": self.product.pk, "primary_mapping": False}
        serializer = VendorProductMappingSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_duplicate_pair_is_rejected(self):
        """Ensure that the same vendor-product pair cannot be mapped twice."""
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product)
        data = {"vendor": self.vendor.pk, "product": self.product.pk, "primary_mapping": False}
        serializer = VendorProductMappingSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)

    def test_second_primary_mapping_for_same_vendor_is_rejected(self):
        """Confirm that a vendor can have only one primary product mapping."""
        product2 = make_product(name="P2", code="P02")
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product, primary_mapping=True)
        data = {"vendor": self.vendor.pk, "product": product2.pk, "primary_mapping": True}
        serializer = VendorProductMappingSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)

    def test_primary_mapping_allowed_for_different_vendors(self):
        """Ensure that different vendors can each have a primary product mapping."""
        vendor2 = make_vendor(name="V2", code="V02")
        product2 = make_product(name="P2", code="P02")
        VendorProductMapping.objects.create(vendor=self.vendor, product=self.product, primary_mapping=True)
        data = {"vendor": vendor2.pk, "product": product2.pk, "primary_mapping": True}
        serializer = VendorProductMappingSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)


class VendorProductMappingAPITest(TestCase):
    """
    Integration tests for VendorProductMapping API endpoints.
    Verifies full lifecycle of mapping records through APIView.
    """

    def setUp(self):
        """Initialize test client and initial data."""
        self.client = APIClient()
        self.list_url = "/api/vendor-product-mappings/"
        self.vendor = make_vendor()
        self.product = make_product()
        self.mapping = VendorProductMapping.objects.create(
            vendor=self.vendor, product=self.product, primary_mapping=False
        )

    def detail_url(self, pk):
        """Construct detail endpoint URL."""
        return f"/api/vendor-product-mappings/{pk}/"

    def test_list_mappings(self):
        """Test bulk retrieval of mapping records."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_by_vendor_id(self):
        """Assure query-param filtering by vendor_id works."""
        response = self.client.get(self.list_url, {"vendor_id": self.vendor.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertEqual(item["vendor"], self.vendor.pk)

    def test_create_mapping(self):
        """Test POST endpoint for creating a new relationship."""
        product2 = make_product(name="P2", code="P02")
        data = {"vendor": self.vendor.pk, "product": product2.pk, "primary_mapping": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_duplicate_mapping_fails(self):
        """Confirm that duplicate creations via API return 400."""
        data = {"vendor": self.vendor.pk, "product": self.product.pk, "primary_mapping": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_mapping(self):
        """Test fetching an individual mapping record."""
        response = self.client.get(self.detail_url(self.mapping.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["vendor"], self.vendor.pk)

    def test_retrieve_nonexistent_mapping_returns_404(self):
        """Verify 404 for missing mapping IDs."""
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_mapping(self):
        """Validate partial update of mapping fields."""
        response = self.client.patch(self.detail_url(self.mapping.pk), {"is_active": False}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_soft_deletes_mapping(self):
        """Assure soft-deletion behavior for mapping records."""
        response = self.client.delete(self.detail_url(self.mapping.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.mapping.refresh_from_db()
        self.assertFalse(self.mapping.is_active)
