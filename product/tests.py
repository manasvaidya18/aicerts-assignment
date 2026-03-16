"""
product/tests.py
Comprehensive unit and integration tests for the Product application.

Tests cover:
  - Serializer validation (name/code constraints, uppercasing).
  - API CRUD operations (List, Create, Retrieve, Update, Soft-Delete).
  - Filtering capabilities.
"""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from .models import Product
from .serializers import ProductSerializer


class ProductSerializerTest(TestCase):
    """
    Tests for ProductSerializer validation logic.
    Ensures that names and codes are properly validated and formatted.
    """

    def test_valid_data_passes(self):
        """Test that valid input data results in a valid serializer."""
        data = {"name": "Python Course", "code": "PC01", "description": "Learn Python", "is_active": True}
        serializer = ProductSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_code_is_uppercased(self):
        """Confirm that the product code is automatically converted to uppercase."""
        data = {"name": "Python Course", "code": "pc01"}
        serializer = ProductSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["code"], "PC01")

    def test_blank_name_is_rejected(self):
        """Verify that a blank name field triggers a validation error."""
        data = {"name": "   ", "code": "PC01"}
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_blank_code_is_rejected(self):
        """Verify that a blank code field triggers a validation error."""
        data = {"name": "Python Course", "code": "   "}
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)

    def test_duplicate_code_is_rejected(self):
        """Ensure that creating a product with an existing code is disallowed."""
        Product.objects.create(name="P1", code="DUP01")
        data = {"name": "P2", "code": "DUP01"}
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)


class ProductAPITest(TestCase):
    """
    Integration tests for Product API endpoints via APIClient.
    Covers the full REST lifecycle and filtering.
    """

    def setUp(self):
        """Prepare the test environment and initial data."""
        self.client = APIClient()
        self.list_url = "/api/products/"
        self.product = Product.objects.create(name="Existing Product", code="EP01")

    def detail_url(self, pk):
        """Helper to construct the detail URL for a product."""
        return f"/api/products/{pk}/"

    def test_list_products(self):
        """Test retrieving the collection of products."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_by_is_active(self):
        """Verify the 'is_active' filter parameter in the list view."""
        response = self.client.get(self.list_url, {"is_active": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertTrue(item["is_active"])

    def test_create_product(self):
        """Test creating a new product via POST."""
        data = {"name": "New Product", "code": "NP01", "is_active": True}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "NP01")

    def test_create_product_missing_name_fails(self):
        """Verify 400 response when mandatory name is missing."""
        response = self.client.post(self.list_url, {"code": "NP99"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_product(self):
        """Test fetching a single product details."""
        response = self.client.get(self.detail_url(self.product.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], "EP01")

    def test_retrieve_nonexistent_product_returns_404(self):
        """Verify 404 response for an invalid product ID."""
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_updates_product(self):
        """Test full update of a product instance."""
        data = {"name": "Updated Product", "code": "EP01"}
        response = self.client.put(self.detail_url(self.product.pk), data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Updated Product")

    def test_patch_partial_update(self):
        """Test partial modification of a product."""
        response = self.client.patch(self.detail_url(self.product.pk), {"name": "Patched"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Patched")

    def test_delete_soft_deletes_product(self):
        """Ensure deletion flags the record as inactive instead of purging it."""
        response = self.client.delete(self.detail_url(self.product.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertFalse(self.product.is_active)
