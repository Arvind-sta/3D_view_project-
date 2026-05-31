"""
Profile view for user profile management.

GET /api/auth/profile/
PUT /api/auth/profile/
"""

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from backend.core.utils.response import error, success, unauthorized
from backend.auth_app.middleware.jwt import jwt_required


@method_decorator(csrf_exempt, name='dispatch')
class ProfileView(View):
    """
    User profile management endpoint.
    """

    @jwt_required
    def get(self, request):
        """
        Get user profile.
        """
        user = request.user

        return success({
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'full_name': user.full_name,
            'bio': user.bio,
            'phone': user.phone,
            'date_of_birth': user.date_of_birth,
            'avatar_url': user.get_avatar_url(),
            'is_verified': user.is_verified,
            'date_joined': user.date_joined.isoformat(),
            'last_login': user.last_login.isoformat() if user.last_login else None,
        })

    @jwt_required
    def put(self, request):
        """
        Update user profile.
        """
        import json
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        user = request.user

        # Update allowed fields
        allowed_fields = ['first_name', 'last_name', 'bio', 'phone', 'date_of_birth']
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])

        # Handle avatar separately if file uploaded
        if 'avatar' in request.FILES:
            user.avatar = request.FILES['avatar']

        user.save()

        return success({
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'full_name': user.full_name,
            'bio': user.bio,
            'phone': user.phone,
        }, 'Profile updated')