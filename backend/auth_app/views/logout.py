"""
Logout view for user authentication.

POST /api/auth/logout/
Headers: Authorization: Bearer <access_token>
Response: { success: true }
"""

from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from backend.core.utils.response import error, success, unauthorized
from backend.auth_app.services.token import token_service
from backend.auth_app.middleware.jwt import jwt_required


@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(View):
    """
    User logout endpoint.

    Invalidates the current session and refresh token.
    """

    @jwt_required
    def post(self, request):
        """
        Handle logout POST request.

        Args:
            request: HTTP request with authorization header

        Returns:
            JSON response confirming logout
        """
        # Get the refresh token from request body
        try:
            import json
            data = json.loads(request.body)
            refresh_token = data.get('refresh_token')
        except (json.JSONDecodeError, KeyError):
            refresh_token = None

        # If refresh token provided, invalidate the session
        if refresh_token:
            from backend.auth_app.models import UserSession
            try:
                session = UserSession.objects.get(
                    refresh_token=refresh_token,
                    user=request.user
                )
                session.invalidate()
            except UserSession.DoesNotExist:
                pass

        # Return success
        return success(message='Logged out successfully')


@method_decorator(csrf_exempt, name='dispatch')
class LogoutAllView(View):
    """
    Logout from all sessions.

    POST /api/auth/logout/all/
    """

    @jwt_required
    def post(self, request):
        """
        Handle logout from all devices.

        Args:
            request: HTTP request with authorization header

        Returns:
            JSON response
        """
        # Invalidate all sessions for the user
        from backend.auth_app.models import UserSession
        UserSession.objects.filter(
            user=request.user,
            is_active=True
        ).update(is_active=False)

        return success(message='Logged out from all devices')