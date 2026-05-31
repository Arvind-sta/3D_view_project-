"""
JWT Authentication Backend for Django.

Allows JWT tokens to be used with Django's authentication system.
"""

from django.conf import settings
from backend.auth_app.services.token import token_service
from backend.auth_app.models import User


class JWTBackend:
    """
    Authentication backend that supports JWT tokens.

    This backend allows JWT tokens to be used with Django's
    authentication framework.
    """

    def authenticate(self, request, token=None, **kwargs):
        """
        Authenticate using a JWT token.

        Args:
            request: HTTP request
            token: JWT token string

        Returns:
            User instance or None
        """
        if not token:
            return None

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

    def get_user(self, user_id):
        """
        Get user by ID.

        Args:
            user_id: User UUID

        Returns:
            User instance or None
        """
        try:
            user = User.objects.get(id=user_id)
            if user.is_active:
                return user
            return None
        except User.DoesNotExist:
            return None