"""
CORS (Cross-Origin Resource Sharing) Middleware for Django.

This middleware handles CORS headers for API requests from the frontend.
"""

from django.conf import settings


class CorsMiddleware:
    """
    Custom CORS middleware that adds appropriate headers to responses.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.allowed_origins = getattr(
            settings,
            'CORS_ALLOWED_ORIGINS',
            ['http://localhost:5173', 'http://localhost:3000']
        )
        self.allow_credentials = getattr(settings, 'CORS_ALLOW_CREDENTIALS', True)

    def __call__(self, request):
        # Get the origin header from the request
        origin = request.META.get('HTTP_ORIGIN', '')

        # Check if the origin is allowed
        if self.is_origin_allowed(origin):
            response = self.get_response(request)

            # Add CORS headers to the response
            response['Access-Control-Allow-Origin'] = origin
            response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS, PATCH'
            response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
            response['Access-Control-Allow-Credentials'] = 'true' if self.allow_credentials else 'false'
            response['Access-Control-Max-Age'] = '3600'

            return response
        else:
            # If origin is not allowed, proceed normally without CORS headers
            return self.get_response(request)

    def is_origin_allowed(self, origin):
        """
        Check if the given origin is allowed.
        """
        if not origin:
            return True  # Allow requests without origin (same-origin)

        # Check exact matches
        if origin in self.allowed_origins:
            return True

        # Check wildcard patterns
        for allowed in self.allowed_origins:
            if allowed == '*':
                return True
            if allowed.endswith('*'):
                # Allow subdomains
                prefix = allowed[:-1]
                if origin.startswith(prefix):
                    return True

        return False