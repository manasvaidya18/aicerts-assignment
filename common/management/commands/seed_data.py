"""
common/management/commands/seed_data.py
Populates the database with sample data for master entities and mappings.
"""
from django.core.management.base import BaseCommand
from vendor.models import Vendor
from product.models import Product
from course.models import Course
from certification.models import Certification
from vendor_product_mapping.models import VendorProductMapping
from product_course_mapping.models import ProductCourseMapping
from course_certification_mapping.models import CourseCertificationMapping


class Command(BaseCommand):
    help = "Seed database with sample data"

    def handle(self, *args, **options):
        self.stdout.write("Seeding data...")

        # 1. Create Vendors
        v1, _ = Vendor.objects.get_or_create(name="Microsoft", code="MSFT", description="Global tech company")
        v2, _ = Vendor.objects.get_or_create(name="Amazon", code="AMZN", description="Cloud and retail")
        v3, _ = Vendor.objects.get_or_create(name="Google", code="GOOG", description="Search and AI")

        # 2. Create Products
        p1, _ = Product.objects.get_or_create(name="Azure", code="AZURE", description="Cloud platform")
        p2, _ = Product.objects.get_or_create(name="AWS", code="AWS", description="Amazon Web Services")
        p3, _ = Product.objects.get_or_create(name="GCP", code="GCP", description="Google Cloud Platform")

        # 3. Create Courses
        c1, _ = Course.objects.get_or_create(name="Azure Solutions Architect", code="AZ-305", description="Architecting Azure")
        c2, _ = Course.objects.get_or_create(name="AWS Solutions Architect Associate", code="SAA-C03", description="Architecting AWS")
        c3, _ = Course.objects.get_or_create(name="GCP Professional Cloud Architect", code="GCP-PCA", description="Architecting GCP")

        # 4. Create Certifications
        cert1, _ = Certification.objects.get_or_create(name="Microsoft Certified: Azure Solutions Architect", code="MS-AZ-305")
        cert2, _ = Certification.objects.get_or_create(name="AWS Certified Solutions Architect – Associate", code="AWS-SAA")
        cert3, _ = Certification.objects.get_or_create(name="Google Professional Cloud Architect", code="GOOG-PCA")

        # 5. Create Mappings
        # Vendor -> Product
        VendorProductMapping.objects.get_or_create(vendor=v1, product=p1, primary_mapping=True)
        VendorProductMapping.objects.get_or_create(vendor=v2, product=p2, primary_mapping=True)
        VendorProductMapping.objects.get_or_create(vendor=v3, product=p3, primary_mapping=True)

        # Product -> Course
        ProductCourseMapping.objects.get_or_create(product=p1, course=c1, primary_mapping=True)
        ProductCourseMapping.objects.get_or_create(product=p2, course=c2, primary_mapping=True)
        ProductCourseMapping.objects.get_or_create(product=p3, course=c3, primary_mapping=True)

        # Course -> Certification
        CourseCertificationMapping.objects.get_or_create(course=c1, certification=cert1, primary_mapping=True)
        CourseCertificationMapping.objects.get_or_create(course=c2, certification=cert2, primary_mapping=True)
        CourseCertificationMapping.objects.get_or_create(course=c3, certification=cert3, primary_mapping=True)

        self.stdout.write(self.style.SUCCESS("Successfully seeded sample data."))
