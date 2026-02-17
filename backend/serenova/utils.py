"""Custom exception handler for SERENOVA API responses."""
from rest_framework.views import exception_handler
from rest_framework.response import Response


def custom_exception_handler(exc, context):
    """
    Custom exception handler following SERENOVA error format.
    Section 16.1: Error Response Format
    """
    response = exception_handler(exc, context)
    
    if response is not None:
        custom_response = {
            'success': False,
            'error': {
                'code': getattr(exc, 'default_code', 'ERROR'),
                'message': str(exc),
                'details': response.data if isinstance(response.data, dict) else {'detail': response.data}
            }
        }
        return Response(custom_response, status=response.status_code)
    
    return response
