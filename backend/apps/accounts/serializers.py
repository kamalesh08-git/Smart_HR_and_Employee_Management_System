"""Serializers for authentication, profile management, and admin user management."""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken, TokenError

from apps.accounts.models import User
from apps.core.utils import split_full_name

ROLE_INPUT_ALIASES = {
    "ADMIN": User.Role.ADMIN,
    "ADMINISTRATOR": User.Role.ADMIN,
    "HR_MANAGER": User.Role.HR_MANAGER,
    "HR MANAGER": User.Role.HR_MANAGER,
    "EMPLOYEE": User.Role.EMPLOYEE,
}


def normalize_role_value(value: str) -> str:
    """Normalize role codes or display labels into canonical User.Role values."""
    cleaned = " ".join((value or "").strip().upper().replace("-", " ").split())
    if cleaned in ROLE_INPUT_ALIASES:
        return ROLE_INPUT_ALIASES[cleaned]
    if value in User.Role.values:
        return value
    raise serializers.ValidationError(
        f"Invalid role '{value}'. Allowed roles: ADMIN, HR_MANAGER, EMPLOYEE."
    )


class UserPublicSerializer(serializers.ModelSerializer):
    """Read-only representation of a user account without sensitive credentials."""

    full_name = serializers.CharField(read_only=True)
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "role",
            "role_display",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """JWT login serializer normalizing email and returning user metadata."""

    @classmethod
    def get_token(cls, user: User):
        token = super().get_token(user)
        token["email"] = user.email
        token["role"] = user.role
        return token

    def validate(self, attrs: dict) -> dict:
        email = attrs.get(self.username_field, "")
        attrs[self.username_field] = email.strip().lower()
        data = super().validate(attrs)
        if not self.user.is_active:
            raise AuthenticationFailed("User account is inactive.")
        data["user"] = UserPublicSerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    """Serializer for revoking a JWT refresh token on logout."""

    refresh = serializers.CharField(required=True, allow_blank=False)

    def save(self, **kwargs) -> None:
        token_str = self.validated_data["refresh"]
        try:
            token = RefreshToken(token_str)
            token.blacklist()
        except TokenError as exc:
            raise serializers.ValidationError({"refresh": "Invalid or expired refresh token."}) from exc


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for authenticated users updating their own password."""

    current_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True)
    confirm_password = serializers.CharField(write_only=True, required=False)

    def validate_current_password(self, value: str) -> str:
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, attrs: dict) -> dict:
        user = self.context["request"].user
        new_password = attrs["new_password"]
        confirm_password = attrs.get("confirm_password")
        if confirm_password is not None and new_password != confirm_password:
            raise serializers.ValidationError(
                {"confirm_password": "New password and confirm password do not match."}
            )
        validate_password(new_password, user=user)
        return attrs

    def save(self, **kwargs) -> User:
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        return user


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer allowing authenticated users to update non-privileged profile fields."""

    full_name = serializers.CharField(required=False, allow_blank=True, write_only=True)
    name = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "full_name", "name", "phone")

    def update(self, instance: User, validated_data: dict) -> User:
        combined_name = validated_data.pop("full_name", None) or validated_data.pop("name", None)
        if combined_name is not None:
            first_name, last_name = split_full_name(combined_name)
            instance.first_name = first_name
            instance.last_name = last_name

        if "first_name" in validated_data:
            instance.first_name = validated_data["first_name"].strip()
        if "last_name" in validated_data:
            instance.last_name = validated_data["last_name"].strip()
        if "phone" in validated_data:
            instance.phone = validated_data["phone"].strip()

        instance.save()
        return instance


class AdminCreateUserSerializer(serializers.ModelSerializer):
    """Serializer used exclusively by Administrators to create user accounts."""

    password = serializers.CharField(write_only=True, required=True)
    full_name = serializers.CharField(required=False, allow_blank=True, write_only=True)
    name = serializers.CharField(required=False, allow_blank=True, write_only=True)
    role = serializers.CharField(default=User.Role.EMPLOYEE)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
            "full_name",
            "name",
            "phone",
            "role",
            "is_active",
        )
        read_only_fields = ("id",)

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return normalized

    def validate_role(self, value: str) -> str:
        return normalize_role_value(value)

    def validate(self, attrs: dict) -> dict:
        combined_name = attrs.pop("full_name", None) or attrs.pop("name", None)
        if combined_name:
            first_name, last_name = split_full_name(combined_name)
            attrs.setdefault("first_name", first_name)
            attrs.setdefault("last_name", last_name)

        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data: dict) -> User:
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class AdminUpdateUserSerializer(serializers.ModelSerializer):
    """Serializer allowing Administrators to update user details, roles, and active status."""

    full_name = serializers.CharField(required=False, allow_blank=True, write_only=True)
    name = serializers.CharField(required=False, allow_blank=True, write_only=True)
    role = serializers.CharField(required=False)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "full_name", "name", "phone", "role", "is_active")

    def validate_role(self, value: str) -> str:
        return normalize_role_value(value)

    def update(self, instance: User, validated_data: dict) -> User:
        combined_name = validated_data.pop("full_name", None) or validated_data.pop("name", None)
        if combined_name is not None:
            first_name, last_name = split_full_name(combined_name)
            instance.first_name = first_name
            instance.last_name = last_name

        for attr, val in validated_data.items():
            setattr(instance, attr, val.strip() if isinstance(val, str) else val)
        instance.save()
        return instance
