"""
common/exceptions.py
Custom exception handler for standardized API error responses.

This module replaces the default DRF exception handling to ensure that all 
error responses (400, 404, 500, etc.) follow a consistent JSON structure:
{
    "success": false,
    "error": { "code": "...", "message": "...", "details": "..." }
}
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

# Standard logger for tracking server-side errors
logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    A custom hook for handling exceptions raised in APIViews.
    
    Args:
        exc: The exception instance raised.
        context: A dictionary containing the view instance and request context.
    """
    # Call DRF's default exception handler first to get the standard response object
    response = exception_handler(exc, context)

    # If response is None, it means DRF didn't handle the error (e.g., a logic 
    # bug resulting in a 500 Internal Server Error).
    if response is None:
        logger.error(f"Unhandled exception in {context['view'].__class__.__name__}: {exc}", exc_info=True)
        return Response(
            {
                "success": False,
                "error": {
                    "code": "server_error",
                    "message": "An internal server error occurred.",
                    "details": str(exc),
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # Standardize the body for all handled 4xx errors
    custom_response_data = {
        "success": False,
        "error": {
            # Use the default_code from the exception class (e.g., 'not_found', 'parse_error')
            "code": getattr(exc, "default_code", "error"),
            "message": "A validation or resource error occurred.",
            "details": response.data,
        }
    }

    # Re-assign the modified data to the response object
    response.data = custom_response_data
    return response
