"""
Standardized API Response Helpers
"""
from rest_framework.response import Response


def success_response(data=None, message='Success', status_code=200, meta=None):
    """Return a standardized success response."""
    response_data = {
        'success': True,
        'message': message,
        'data': data
    }
    if meta:
        response_data['meta'] = meta
    return Response(response_data, status=status_code)


def error_response(message='Error', errors=None, status_code=400):
    """Return a standardized error response."""
    response_data = {
        'success': False,
        'message': message
    }
    if errors:
        response_data['errors'] = errors
    return Response(response_data, status=status_code)
