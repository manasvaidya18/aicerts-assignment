"""
certification/tests.py
Comprehensive unit and integration tests for the Certification application.

Covers:
  - Validation of certification names and unique codes.
  - CRUD operations (List, Create, Retrieve, Update, Soft-Delete).
  - Advanced filtering (e.g., certification by linked course_id).
"""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from .models import Certification
from .serializers import CertificationSerializer
from course.models import Course
from course_certification_mapping.models import CourseCertificationMapping


class CertificationSerializerTest(TestCase):
    """
    Tests for CertificationSerializer validation logic.
    Ensures name presence, code uniqueness, and code formatting rules.
    """

    def test_valid_data_passes(self):
        """Verify that representative valid data is accepted."""
        data = {"name": "AWS Certified", "code": "AWS01", "description": "Cloud cert", "is_active": True}
        serializer = CertificationSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_code_is_uppercased(self):
        """Confirm that certificates codes are automatically uppercased."""
        data = {"name": "AWS Certified", "code": "aws01"}
        serializer = CertificationSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["code"], "AWS01")

    def test_blank_name_is_rejected(self):
        """Confirm that whitespace-only names fail validation."""
        data = {"name": "   ", "code": "AWS01"}
        serializer = CertificationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_blank_code_is_rejected(self):
        """Confirm that whitespace-only codes fail validation."""
        data = {"name": "AWS Certified", "code": "   "}
        serializer = CertificationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)

    def test_duplicate_code_is_rejected(self):
        """Ensure that duplicate codes are not allowed for certifications."""
        Certification.objects.create(name="C1", code="DUP01")
        data = {"name": "C2", "code": "DUP01"}
        serializer = CertificationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)


class CertificationAPITest(TestCase):
    """
    Integration tests for Certification API endpoints via APIClient.
    Verifies CRUD behavior and advanced list filtering.
    """

    def setUp(self):
        """Prepare test environment and common artifacts."""
        self.client = APIClient()
        self.list_url = "/api/certifications/"
        self.cert = Certification.objects.create(name="Existing Cert", code="EC01")

    def detail_url(self, pk):
        """Construct detail endpoint URL."""
        return f"/api/certifications/{pk}/"

    def test_list_certifications(self):
        """Verify bulk retrieval of certifications."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_by_is_active(self):
        """Validate result filtering by active status."""
        response = self.client.get(self.list_url, {"is_active": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertTrue(item["is_active"])

    def test_filter_by_course_id(self):
        """Validate filtering certifications based on the associated Course ID."""
        course = Course.objects.create(name="Test Course", code="TC01")
        CourseCertificationMapping.objects.create(course=course, certification=self.cert)
        response = self.client.get(self.list_url, {"course_id": course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = [item["id"] for item in response.data]
        self.assertIn(self.cert.pk, ids)

    def test_create_certification(self):
        """Test POST endpoint for record creation."""
        data = {"name": "New Cert", "code": "NC01", "is_active": True}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "NC01")

    def test_create_certification_missing_name_fails(self):
        """Handle error scenario for missing payload fields."""
        response = self.client.post(self.list_url, {"code": "NC99"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_certification(self):
        """Validate GET request for individual records."""
        response = self.client.get(self.detail_url(self.cert.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], "EC01")

    def test_retrieve_nonexistent_returns_404(self):
        """Ensure correct HTTP status for missing identifiers."""
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_updates_certification(self):
        """Validate full-update logic."""
        data = {"name": "Updated Cert", "code": "EC01"}
        response = self.client.put(self.detail_url(self.cert.pk), data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Updated Cert")

    def test_patch_partial_update(self):
        """Validate partial update of flags/fields."""
        response = self.client.patch(self.detail_url(self.cert.pk), {"is_active": False}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data["is_active"])

    def test_delete_soft_deletes_certification(self):
        """Confirm DELETE operation sets is_active to False."""
        response = self.client.delete(self.detail_url(self.cert.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.cert.refresh_from_db()
        self.assertFalse(self.cert.is_active)
