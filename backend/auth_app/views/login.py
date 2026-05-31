"""
Login view for user authentication.

POST /api/auth/login/
Request body: { username, password }
Response: { access_token, refresh_token, user }
"""

from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth import authenticate

from backend.core.utils.response import error, success
from backend.auth_app.services.token import token_service
from backend.auth_app.models import User, UserSession
from django.conf import settings
import uuid


@method_decorator(csrf_exempt, name='dispatch')
class LoginView(View):
    """
    User login endpoint.

    Accepts username and password, returns JWT tokens on success.
    """

    def post(self, request):
        """
        Handle login POST request.

        Args:
            request: HTTP request with username and password

        Returns:
            JSON response with tokens or error
        """
        # Parse request body
        try:
            import json
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        username = data.get('username')
        password = data.get('password')

        # Validate input
        if not username or not password:
            return error('Username and password are required', 'MISSING_CREDENTIALS')

        # Authenticate user
        user = authenticate(username=username, password=password)

        if user is None:
            # Try with email
            try:
                user_obj = User.objects.get(email=username)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass

        if user is None or not user.is_active:
            return error('Invalid credentials', 'INVALID_CREDENTIALS', status=401)

        # Generate tokens
        tokens = token_service.generate_token_pair(user)

        # Create session
        device_info = request.META.get('HTTP_USER_AGENT', 'Unknown')[:255]
        ip_address = self.get_client_ip(request)

        session = UserSession.objects.create(
            user=user,
            refresh_token=tokens['refresh_token'],
            device_info=device_info,
            ip_address=ip_address,
            expires_at=self.get_expiration_time()
        )

        # Update user activity
        user.update_activity()

        # Return response
        return success({
            'tokens': {
                'access': tokens['access_token'],
                'refresh': tokens['refresh_token'],
            },
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
            }
        }, 'Login successful')

    def get_client_ip(self, request):
        """
        Get the client's IP address from the request.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def get_expiration_time(self):
        """
        Get the expiration time for the session.
        """
        from datetime import timedelta
        return timezone.now() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)


# Import timezone at module level
from django.utils import timezone