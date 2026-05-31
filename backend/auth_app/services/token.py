"""
JWT Token Service for authentication.

Handles token generation, validation, and refresh.
"""

import jwt
import uuid
from datetime import datetime, timedelta, timezone as dt_timezone
from django.conf import settings
from django.utils import timezone


class TokenService:
    """
    Service for JWT token operations.

    Handles:
    - Access token generation
    - Refresh token generation
    - Token validation
    - Token refresh
    """

    def __init__(self):
        self.secret_key = settings.JWT_SECRET_KEY
        self.algorithm = settings.JWT_ALGORITHM
        self.access_expire_minutes = settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_expire_days = settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS

    def generate_access_token(self, user):
        """
        Generate an access token for a user.

        Args:
            user: User instance

        Returns:
            JWT access token string
        """
        payload = {
            'user_id': str(user.id),
            'username': user.username,
            'email': user.email,
            'type': 'access',
            'exp': datetime.utcnow() + timedelta(minutes=self.access_expire_minutes),
            'iat': datetime.utcnow(),
        }

        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def generate_refresh_token(self, user):
        """
        Generate a refresh token for a user.

        Args:
            user: User instance

        Returns:
            JWT refresh token string
        """
        payload = {
            'user_id': str(user.id),
            'type': 'refresh',
            'jti': str(uuid.uuid4()),  # JWT ID for token identification
            'exp': datetime.utcnow() + timedelta(days=self.refresh_expire_days),
            'iat': datetime.utcnow(),
        }

        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

    def generate_token_pair(self, user):
        """
        Generate both access and refresh tokens.

        Args:
            user: User instance

        Returns:
            Dict with access_token and refresh_token
        """
        return {
            'access_token': self.generate_access_token(user),
            'refresh_token': self.generate_refresh_token(user),
            'token_type': 'Bearer',
            'expires_in': self.access_expire_minutes * 60,
        }

    def verify_token(self, token, token_type='access'):
        """
        Verify and decode a JWT token.

        Args:
            token: JWT token string
            token_type: Type of token ('access' or 'refresh')

        Returns:
            Decoded token payload or None if invalid
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )

            # Verify token type
            if payload.get('type') != token_type:
                return None

            # Check expiration
            exp = payload.get('exp')
            if exp and datetime.fromtimestamp(exp, tz=dt_timezone.utc) < timezone.now():
                return None

            return payload

        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def refresh_access_token(self, refresh_token):
        """
        Generate a new access token using a refresh token.

        Args:
            refresh_token: Valid refresh token

        Returns:
            New access token or None if refresh token is invalid
        """
        payload = self.verify_token(refresh_token, 'refresh')
        if not payload:
            return None

        # Get user from payload
        from backend.auth_app.models import User

        try:
            user = User.objects.get(id=payload.get('user_id'))
            return self.generate_access_token(user)
        except User.DoesNotExist:
            return None

    def decode_token(self, token):
        """
        Decode a token without verification (for debugging).

        Args:
            token: JWT token string

        Returns:
            Decoded payload or None
        """
        try:
            return jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                options={'verify_signature': False}
            )
        except jwt.InvalidTokenError:
            return None


# Singleton instance
token_service = TokenService()