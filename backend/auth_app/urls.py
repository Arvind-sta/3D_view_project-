"""
URL patterns for auth_app.

/api/auth/
"""

from django.urls import path
from backend.auth_app.views.login import LoginView
from backend.auth_app.views.logout import LogoutView, LogoutAllView
from backend.auth_app.views.register import RegisterView
from backend.auth_app.views.refresh import RefreshTokenView
from backend.auth_app.views.profile import ProfileView
from backend.auth_app.views.me import CurrentUserView

urlpatterns = [
    # Authentication
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('logout/all/', LogoutAllView.as_view(), name='logout_all'),
    path('register/', RegisterView.as_view(), name='register'),
    path('refresh/', RefreshTokenView.as_view(), name='token_refresh'),

    # User profile
    path('me/', CurrentUserView.as_view(), name='current_user'),
    path('profile/', ProfileView.as_view(), name='profile'),
]