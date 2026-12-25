"""URL routes for authentication and user account management."""

from django.urls import path

from apps.accounts.views import (
    AdminUserDetailView,
    AdminUserListCreateView,
    ChangePasswordView,
    CurrentUserProfileView,
    LoginView,
    LogoutView,
    RefreshTokenView,
)

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", RefreshTokenView.as_view(), name="auth-refresh"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", CurrentUserProfileView.as_view(), name="auth-me"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
    path("users/", AdminUserListCreateView.as_view(), name="user-list-create"),
    path("users/<int:pk>/", AdminUserDetailView.as_view(), name="user-detail"),
]
