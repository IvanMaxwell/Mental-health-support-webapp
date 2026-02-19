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


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from django.utils import timezone

@api_view(['GET'])
@permission_classes([AllowAny])
def status_view(request):
    """Heartbeat endpoint for E2E tests and health checks."""
    return Response({
        'success': True,
        'data': {
            'status': 'online',
            'timestamp': timezone.now(),
            'version': '1.0.0'
        }
    })

def home_view(request):
    """Friendly root view to confirm server is up."""
    from django.http import HttpResponse
    return HttpResponse("""
        <div style="font-family: sans-serif; padding: 50px; text-align: center;">
            <h1 style="color: #4a90e2;">SERENOVA Backend is ONLINE</h1>
            <p>The API is running successfully on 0.0.0.0:8000.</p>
            <p>Please use the frontend at: <a href='http://localhost:3000'>http://localhost:3000</a></p>
            <p style="margin-top: 20px;">
                <a href='/api/status/' style="color: #64748b; text-decoration: none; border: 1px solid #ddd; padding: 5px 15px; border-radius: 5px;">View API Status</a>
            </p>
        </div>
    """)
