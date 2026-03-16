"""
course_certification_mapping/tests.py
Comprehensive unit and integration tests for Course-Certification mapping.

Tests focus on validation of unique relationships and primary associations,
alongside full API CRUD verification.
"""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from course.models import Course
from certification.models import Certification
from .models import CourseCertificationMapping
from .serializers import CourseCertificationMappingSerializer


def make_course(name="C", code="C01"):
    """Prepare a Course instance for dependency satisfaction."""
    return Course.objects.create(name=name, code=code)


def make_certification(name="CERT", code="CERT01"):
    """Prepare a Certification instance for dependency satisfaction."""
    return Certification.objects.create(name=name, code=code)


class CourseCertificationMappingSerializerTest(TestCase):
    """
    Tests for CourseCertificationMappingSerializer validation logic.
    Assures integrity of course-to-certification business rules.
    """

    def setUp(self):
        """Provision initial mock data."""
        self.course = make_course()
        self.cert = make_certification()

    def test_valid_mapping_passes(self):
        """Confirm that healthy data yields a valid serializer."""
        data = {"course": self.course.pk, "certification": self.cert.pk, "primary_mapping": False}
        serializer = CourseCertificationMappingSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_duplicate_pair_is_rejected(self):
        """Block mapping of redundant course-cert pairs."""
        CourseCertificationMapping.objects.create(course=self.course, certification=self.cert)
        data = {"course": self.course.pk, "certification": self.cert.pk, "primary_mapping": False}
        serializer = CourseCertificationMappingSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)

    def test_second_primary_for_same_course_is_rejected(self):
        """Enforce single-primary-cert-per-course rule."""
        cert2 = make_certification(name="CERT2", code="CERT02")
        CourseCertificationMapping.objects.create(course=self.course, certification=self.cert, primary_mapping=True)
        data = {"course": self.course.pk, "certification": cert2.pk, "primary_mapping": True}
        serializer = CourseCertificationMappingSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)

    def test_primary_allowed_for_different_courses(self):
        """Assure primary certs can belong to separate courses simultaneously."""
        course2 = make_course(name="C2", code="C02")
        cert2 = make_certification(name="CERT2", code="CERT02")
        CourseCertificationMapping.objects.create(course=self.course, certification=self.cert, primary_mapping=True)
        data = {"course": course2.pk, "certification": cert2.pk, "primary_mapping": True}
        serializer = CourseCertificationMappingSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)


class CourseCertificationMappingAPITest(TestCase):
    """
    Integration tests for CourseCertificationMapping API endpoints.
    Verifies full lifecycle of mapping records via REST endpoints.
    """

    def setUp(self):
        """Bootstrap testing client and records."""
        self.client = APIClient()
        self.list_url = "/api/course-certification-mappings/"
        self.course = make_course()
        self.cert = make_certification()
        self.mapping = CourseCertificationMapping.objects.create(
            course=self.course, certification=self.cert, primary_mapping=False
        )

    def detail_url(self, pk):
        """Helper to yield detail URL for ID."""
        return f"/api/course-certification-mappings/{pk}/"

    def test_list_mappings(self):
        """Test bulk retrieval functionality."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_by_course_id(self):
        """Verify course-based result refinement."""
        response = self.client.get(self.list_url, {"course_id": self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertEqual(item["course"], self.course.pk)

    def test_filter_by_certification_id(self):
        """Verify certification-based result refinement."""
        response = self.client.get(self.list_url, {"certification_id": self.cert.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertEqual(item["certification"], self.cert.pk)

    def test_create_mapping(self):
        """Validate course-cert mapping creation."""
        cert2 = make_certification(name="CERT2", code="CERT02")
        data = {"course": self.course.pk, "certification": cert2.pk, "primary_mapping": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_duplicate_mapping_fails(self):
        """Confirm error block for creating redundant mappings via API."""
        data = {"course": self.course.pk, "certification": self.cert.pk, "primary_mapping": False}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_mapping(self):
        """Validate single mapping retrieval."""
        response = self.client.get(self.detail_url(self.mapping.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_nonexistent_returns_404(self):
        """Verify correct status code for missing mapping resources."""
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_mapping(self):
        """Validate record update behavior."""
        response = self.client.patch(self.detail_url(self.mapping.pk), {"is_active": False}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_soft_deletes_mapping(self):
        """Confirm soft-deletion upon DELETE call."""
        response = self.client.delete(self.detail_url(self.mapping.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.mapping.refresh_from_db()
        self.assertFalse(self.mapping.is_active)
