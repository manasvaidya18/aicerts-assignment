"""
product_course_mapping/tests.py
Comprehensive unit and integration tests for the Product-Course mapping.

Tests cover:
  - Serializer validation (duplicate pairs, multiple primary mappings per product).
  - API CRUD operations (List, Create, Retrieve, Soft-Delete).
  - Filtering by product_id and course_id.
"""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from product.models import Product
from course.models import Course
from .models import ProductCourseMapping
from .serializers import ProductCourseMappingSerializer


def make_product(name="P", code="P01"):
    """Utility to create a Product for testing."""
    return Product.objects.create(name=name, code=code)


def make_course(name="C", code="C01"):
    """Utility to create a Course for testing."""
    return Course.objects.create(name=name, code=code)


class ProductCourseMappingSerializerTest(TestCase):
    """
    Tests for ProductCourseMappingSerializer validation logic.
    Assures compliance with business rules regarding mapping uniqueness and primary links.
    """

    def setUp(self):
        """Prepare product and course instances."""
        self.product = make_product()
        self.course = make_course()

    def test_valid_mapping_passes(self):
        """Verify that a standard unique mapping is accepted."""
        data = {"product": self.product.pk, "course": self.course.pk, "primary_mapping": False}
        serializer = ProductCourseMappingSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_duplicate_pair_is_rejected(self):
        """Ensure that a duplicate product-course pair cannot be mapped."""
        ProductCourseMapping.objects.create(product=self.product, course=self.course)
        data = {"product": self.product.pk, "course": self.course.pk, "primary_mapping": False}
        serializer = ProductCourseMappingSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)

    def test_second_primary_for_same_product_is_rejected(self):
        """Confirm primary mapping uniqueness for a single product."""
        course2 = make_course(name="C2", code="C02")
        ProductCourseMapping.objects.create(product=self.product, course=self.course, primary_mapping=True)
        data = {"product": self.product.pk, "course": course2.pk, "primary_mapping": True}
        serializer = ProductCourseMappingSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)

    def test_primary_allowed_for_different_products(self):
        """Ensure primary mappings can exist for separate, distinct products."""
        product2 = make_product(name="P2", code="P02")
        course2 = make_course(name="C2", code="C02")
        ProductCourseMapping.objects.create(product=self.product, course=self.course, primary_mapping=True)
        data = {"product": product2.pk, "course": course2.pk, "primary_mapping": True}
        serializer = ProductCourseMappingSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)


class ProductCourseMappingAPITest(TestCase):
    """
    Integration tests for ProductCourseMapping API endpoints.
    Verifies that the API correctly handles mapping lifecycle and filtering.
    """

    def setUp(self):
        """Initialize test client and seed data."""
        self.client = APIClient()
        self.list_url = "/api/product-course-mappings/"
        self.product = make_product()
        self.course = make_course()
        self.mapping = ProductCourseMapping.objects.create(
            product=self.product, course=self.course, primary_mapping=False
        )

    def detail_url(self, pk):
        """Helper to construct detail URL."""
        return f"/api/product-course-mappings/{pk}/"

    def test_list_mappings(self):
        """Validate mapping collection retrieval."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_by_product_id(self):
        """Validate product-based results filtering."""
        response = self.client.get(self.list_url, {"product_id": self.product.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertEqual(item["product"], self.product.pk)

    def test_filter_by_course_id(self):
        """Validate course-based results filtering."""
        response = self.client.get(self.list_url, {"course_id": self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertEqual(item["course"], self.course.pk)

    def test_create_mapping(self):
        """Test POST request for relationship creation."""
        course2 = make_course(name="C2", code="C02")
        data = {"product": self.product.pk, "course": course2.pk, "primary_mapping": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_duplicate_mapping_fails(self):
        """Handle 400 response for duplicate mapping requests."""
        data = {"product": self.product.pk, "course": self.course.pk, "primary_mapping": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_mapping(self):
        """Verify individual mapping retrieval."""
        response = self.client.get(self.detail_url(self.mapping.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_nonexistent_returns_404(self):
        """Assert correct handling of missing mapping IDs."""
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_mapping(self):
        """Validate logical soft-update of mapping instance."""
        response = self.client.patch(self.detail_url(self.mapping.pk), {"is_active": False}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_soft_deletes_mapping(self):
        """Confirm mapping is soft-deleted on DELETE request."""
        response = self.client.delete(self.detail_url(self.mapping.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.mapping.refresh_from_db()
        self.assertFalse(self.mapping.is_active)
