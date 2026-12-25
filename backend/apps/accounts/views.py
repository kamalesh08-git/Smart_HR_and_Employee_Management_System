"""Views for JWT authentication, profile management, and admin user accounts."""

from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.accounts.models import User
from apps.accounts.serializers import (
    AdminCreateUserSerializer,
    AdminUpdateUserSerializer,
    ChangePasswordSerializer,
    EmailTokenObtainPairSerializer,
    LogoutSerializer,
    ProfileUpdateSerializer,
    UserPublicSerializer,
)
from apps.audit_logs.models import AuditLog
from apps.audit_logs.services import record_audit_log
from apps.core.permissions import IsAdmin


class LoginView(TokenObtainPairView):
    """Authenticate with email and password to receive JWT access and refresh tokens."""

    permission_classes = (AllowAny,)
    serializer_class = EmailTokenObtainPairSerializer


class RefreshTokenView(TokenRefreshView):
    """Exchange a valid refresh token for a new JWT access token."""

    permission_classes = (AllowAny,)


class LogoutView(APIView):
    """Revoke the provided JWT refresh token."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(
        summary="Logout and revoke refresh token",
        request=LogoutSerializer,
        responses={200: dict},
        tags=["Authentication"],
    )
    def post(self, request, *args, **kwargs) -> Response:
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.LOGOUT,
            entity_type="User",
            entity_id=request.user.pk,
            request=request,
        )
        return Response(
            {"success": True, "message": "Logged out successfully."},
            status=status.HTTP_200_OK,
        )


class CurrentUserProfileView(APIView):
    """Retrieve or update the authenticated user's profile."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(
        summary="Get current user profile",
        responses={200: UserPublicSerializer},
        tags=["Authentication"],
    )
    def get(self, request, *args, **kwargs) -> Response:
        return Response(UserPublicSerializer(request.user).data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Update current user profile",
        request=ProfileUpdateSerializer,
        responses={200: UserPublicSerializer},
        tags=["Authentication"],
    )
    def patch(self, request, *args, **kwargs) -> Response:
        serializer = ProfileUpdateSerializer(
            instance=request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserPublicSerializer(user).data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Replace current user profile fields",
        request=ProfileUpdateSerializer,
        responses={200: UserPublicSerializer},
        tags=["Authentication"],
    )
    def put(self, request, *args, **kwargs) -> Response:
        return self.patch(request, *args, **kwargs)


class ChangePasswordView(APIView):
    """Allow an authenticated user to change their own password."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(
        summary="Change current user password",
        request=ChangePasswordSerializer,
        responses={200: dict},
        tags=["Authentication"],
    )
    def post(self, request, *args, **kwargs) -> Response:
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.PASSWORD_CHANGE,
            entity_type="User",
            entity_id=request.user.pk,
            request=request,
        )
        return Response(
            {"success": True, "message": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )


class AdminUserListCreateView(generics.ListCreateAPIView):
    """List or create user accounts (Administrator only)."""

    permission_classes = (IsAdmin,)
    queryset = User.objects.all().order_by("-created_at")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AdminCreateUserSerializer
        return UserPublicSerializer

    def create(self, request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        record_audit_log(
            actor=request.user,
            action=AuditLog.Action.CREATE,
            entity_type="User",
            entity_id=user.pk,
            changes={"email": user.email, "role": user.role},
            request=request,
        )
        return Response(UserPublicSerializer(user).data, status=status.HTTP_201_CREATED)


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve or update a user account (Administrator only; deletion disabled)."""

    permission_classes = (IsAdmin,)
    queryset = User.objects.all()
    http_method_names = ["get", "patch", "put", "head", "options"]

    def get_serializer_class(self):
        if self.request.method in ("PATCH", "PUT"):
            return AdminUpdateUserSerializer
        return UserPublicSerializer

    def update(self, request, *args, **kwargs) -> Response:
        partial = kwargs.pop("partial", True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserPublicSerializer(user).data, status=status.HTTP_200_OK)
