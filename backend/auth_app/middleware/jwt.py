"""
JWT Authentication Middleware.

Middleware and decorators for JWT-based authentication.
"""

import jwt
from functools import wraps
from django.conf import settings
from django.http import JsonResponse
from django.core.exceptions import PermissionDenied

from backend.auth_app.services.token import token_service
from backend.auth_app.models import User


def get_user_from_token(token):
    """
    Extract user from JWT token.

    Args:
        token: JWT access token string

    Returns:
        User instance or None
    """
    payload = token_service.verify_token(token, 'access')
    if not payload:
        return None

    try:
        user = User.objects.get(id=payload.get('user_id'))
        if user.is_active:
            return user
        return None
    except User.DoesNotExist:
        return None


def jwt_required(view_func):
    """
    Decorator to require JWT authentication.
    Works with both function-based views and class-based view methods.
    """
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        # Detect whether this is a CBV method (first arg is view instance)
        # or a function view (first arg is HttpRequest).
        if args and hasattr(args[0], 'META'):
            # Function-based view: args[0] is the request
            request = args[0]
        elif len(args) >= 2 and hasattr(args[1], 'META'):
            # Class-based view method: args[0] is self, args[1] is request
            request = args[1]
        else:
            return JsonResponse({
                'success': False,
                'error': {'code': 'UNAUTHORIZED', 'message': 'Authorization header required'}
            }, status=401)

        # Get token from Authorization header
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')

        if not auth_header:
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'UNAUTHORIZED',
                    'message': 'Authorization header required'
                }
            }, status=401)

        # Parse Bearer token
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'INVALID_TOKEN',
                    'message': 'Invalid authorization header format'
                }
            }, status=401)

        token = parts[1]

        # Verify token and get user
        user = get_user_from_token(token)
        if not user:
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'INVALID_TOKEN',
                    'message': 'Invalid or expired token'
                }
            }, status=401)

        # Attach user to request
        request.user = user
        request.jwt_token = token

        return view_func(*args, **kwargs)

    return wrapper


class JWTAuthenticationMiddleware:
    """
    Django middleware for JWT authentication.

    Add to MIDDLEWARE list to enable JWT authentication for all requests.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip for admin URLs
        if request.path.startswith('/admin/'):
            return self.get_response(request)

        # Skip for health check
        if request.path in ['/health/', '/api/health/']:
            return self.get_response(request)

        # Get token from Authorization header
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')

        if auth_header:
            parts = auth_header.split()
            if len(parts) == 2 and parts[0].lower() == 'bearer':
                token = parts[1]
                user = get_user_from_token(token)
                if user:
                    request.user = user
                    request.jwt_token = token

        return self.get_response(request)