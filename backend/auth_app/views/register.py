"""
Register view for user registration.

POST /api/auth/register/
"""

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth import get_user_model
from django.db import IntegrityError

from backend.core.utils.response import error, success
from backend.auth_app.services.token import token_service

User = get_user_model()


@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(View):
    """
    User registration endpoint.
    """

    def post(self, request):
        """
        Handle registration POST request.
        """
        import json
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        first_name = data.get('first_name', '')
        last_name = data.get('last_name', '')

        # Validate input
        if not username or not email or not password:
            return error('Username, email, and password are required', 'MISSING_FIELDS')

        # Check password length
        if len(password) < 8:
            return error('Password must be at least 8 characters', 'WEAK_PASSWORD')

        # Create user
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
        except IntegrityError as e:
            if 'username' in str(e):
                return error('Username already exists', 'USERNAME_EXISTS')
            if 'email' in str(e):
                return error('Email already exists', 'EMAIL_EXISTS')
            return error('User already exists', 'USER_EXISTS')

        # Generate tokens
        tokens = token_service.generate_token_pair(user)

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
        }, 'Registration successful', status=201)