"""
course/tests.py
Comprehensive unit and integration tests for the Course application.

Tests focus on validation of course names and unique codes, as well as 
ensuring APIView-based endpoints function correctly for CRUD.
"""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from .models import Course
from .serializers import CourseSerializer


class CourseSerializerTest(TestCase):
    """
    Tests for CourseSerializer validation logic.
    Ensures that course metadata is valid and consistent.
    """

    def test_valid_data_passes(self):
        """Test that correctly formatted input passes validation."""
        data = {"name": "Django Basics", "code": "DJ01", "description": "Intro to Django", "is_active": True}
        serializer = CourseSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_code_is_uppercased(self):
        """Verify the automatic conversion of course code to uppercase."""
        data = {"name": "Django Basics", "code": "dj01"}
        serializer = CourseSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["code"], "DJ01")

    def test_blank_name_is_rejected(self):
        """Confirm that names consisting only of whitespace are blocked."""
        data = {"name": "   ", "code": "DJ01"}
        serializer = CourseSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_blank_code_is_rejected(self):
        """Confirm that codes consisting only of whitespace are blocked."""
        data = {"name": "Django Basics", "code": "   "}
        serializer = CourseSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)

    def test_duplicate_code_is_rejected(self):
        """Ensure uniqueness of course codes across the system."""
        Course.objects.create(name="C1", code="DUP01")
        data = {"name": "C2", "code": "DUP01"}
        serializer = CourseSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("code", serializer.errors)


class CourseAPITest(TestCase):
    """
    Integration tests for Course API endpoints via APIClient.
    Verifies that List, Create, Retrieve, Update, and Delete endpoints work correctly.
    """

    def setUp(self):
        """Initialize test environment variables."""
        self.client = APIClient()
        self.list_url = "/api/courses/"
        self.course = Course.objects.create(name="Existing Course", code="EC01")

    def detail_url(self, pk):
        """Helper for detail endpoint paths."""
        return f"/api/courses/{pk}/"

    def test_list_courses(self):
        """Validate course list retrieval."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_by_is_active(self):
        """Assure 'is_active' filter logic in list view."""
        response = self.client.get(self.list_url, {"is_active": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for item in response.data:
            self.assertTrue(item["is_active"])

    def test_create_course(self):
        """Validate course creation POST workflow."""
        data = {"name": "New Course", "code": "NC01", "is_active": True}
        response = self.client.post(self.list_url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], "NC01")

    def test_create_course_missing_name_fails(self):
        """Confirm server rejects data without mandatory name."""
        response = self.client.post(self.list_url, {"code": "NC99"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_course(self):
        """Validate fetching specific course by ID."""
        response = self.client.get(self.detail_url(self.course.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], "EC01")

    def test_retrieve_nonexistent_course_returns_404(self):
        """Assure graceful 404 response for missing IDs."""
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_updates_course(self):
        """Validate full update of course instance."""
        data = {"name": "Updated Course", "code": "EC01"}
        response = self.client.put(self.detail_url(self.course.pk), data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Updated Course")

    def test_patch_partial_update(self):
        """Validate partial update behavior."""
        response = self.client.patch(self.detail_url(self.course.pk), {"name": "Patched"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Patched")

    def test_delete_soft_deletes_course(self):
        """Assure soft-deletion works by updating is_active flag."""
        response = self.client.delete(self.detail_url(self.course.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.course.refresh_from_db()
        self.assertFalse(self.course.is_active)
