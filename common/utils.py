"""
common/utils.py
Utility helpers shared across all apps in this project.
"""
from rest_framework.exceptions import NotFound

def get_object_or_404_response(model_class, **kwargs):
    """
    Attempt to fetch a single object from the database using provided filter criteria (**kwargs).
    
    If the object exists, it is returned. 
    If it does not exist, a DRF `NotFound` exception is raised, which is 
    automatically caught by the custom exception handler to return a 
    standardized 404 JSON response.

    Usage in a view:
        vendor = get_object_or_404_response(Vendor, pk=pk)
        # Execution continues only if vendor is found. 
        # Otherwise, a 404 is returned to the client immediately.
    """
    try:
        return model_class.objects.get(**kwargs)
    except model_class.DoesNotExist:
        # Raising NotFound ensures consistency across all Detail APIs.
        raise NotFound(detail=f"{model_class.__name__} not found.")
