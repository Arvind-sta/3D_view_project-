"""
Current user view.

GET /api/auth/me/
"""

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from backend.core.utils.response import success, unauthorized
from backend.auth_app.middleware.jwt import jwt_required


@method_decorator(csrf_exempt, name='dispatch')
class CurrentUserView(View):
    """
    Current authenticated user endpoint.
    """

    @jwt_required
    def get(self, request):
        """
        Get current user information.
        """
        user = request.user

        return success({
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'avatar_url': user.get_avatar_url(),
            'is_verified': user.is_verified,
            'date_joined': user.date_joined.isoformat() if user.date_joined else None,
            'last_activity': user.last_activity.isoformat() if user.last_activity else None,
        })