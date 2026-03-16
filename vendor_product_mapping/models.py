"""
vendor_product_mapping/models.py
Defines the mapping between Vendors and Products.

This model manages the relationship between a vendor and the products they 
provide. It enforces business rules to ensure data integrity.
"""
from django.db import models
from django.db.models import Q, UniqueConstraint
from common.models import TimeStampedModel
from vendor.models import Vendor
from product.models import Product


class VendorProductMapping(TimeStampedModel):
    """
    Model representing a link between a Vendor and a Product.
    
    Business Logic:
      - Duplicate pairs (same vendor and same product) are prohibited.
      - Each vendor can have at most ONE 'primary' product mapping.
    
    Attributes:
        vendor (ForeignKey): Reference to the Vendor master record.
        product (ForeignKey): Reference to the Product master record.
        primary_mapping (bool): Flag indicating if this is the main product for the vendor.
    """
    vendor = models.ForeignKey(
        Vendor, 
        on_delete=models.CASCADE, 
        related_name="vendorproductmapping",
        help_text="The vendor providing the product."
    )
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name="vendorproductmapping",
        help_text="The product provided by the vendor."
    )
    primary_mapping = models.BooleanField(
        default=False,
        help_text="Mark as True if this is the primary product for this vendor."
    )

    class Meta:
        constraints = [
            # Prevent duplicate (vendor, product) pairs
            UniqueConstraint(
                fields=["vendor", "product"], 
                name="unique_vendor_product"
            ),
            # Enforce single primary mapping per vendor using a partial index
            UniqueConstraint(
                fields=["vendor"],
                condition=Q(primary_mapping=True),
                name="unique_primary_vendor_product",
            ),
        ]

    def __str__(self):
        """String representation of the mapping relationship."""
        return f"{self.vendor} -> {self.product} (primary={self.primary_mapping})"
