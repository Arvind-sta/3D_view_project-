"""
Token refresh view.

POST /api/auth/refresh/
"""

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from backend.core.utils.response import error, success
from backend.auth_app.services.token import token_service


@method_decorator(csrf_exempt, name='dispatch')
class RefreshTokenView(View):
    """
    Token refresh endpoint.

    Use refresh token to get new access token.
    """

    def post(self, request):
        """
        Handle refresh POST request.
        """
        import json
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        refresh_token = data.get('refresh_token')

        if not refresh_token:
            return error('Refresh token is required', 'MISSING_TOKEN')

        # Verify refresh token
        payload = token_service.verify_token(refresh_token, 'refresh')
        if not payload:
            return error('Invalid or expired refresh token', 'INVALID_TOKEN')

        # Generate new access token
        access_token = token_service.refresh_access_token(refresh_token)
        if not access_token:
            return error('Could not refresh token', 'REFRESH_FAILED')

        return success({
            'access_token': access_token,
            'token_type': 'Bearer',
            'expires_in': token_service.access_expire_minutes * 60,
        }, 'Token refreshed')