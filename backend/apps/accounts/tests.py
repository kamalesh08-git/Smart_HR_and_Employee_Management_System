"""Unit tests for custom User model and manager configuration."""

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError

from apps.accounts.models import User


class TestCustomUserModel:
    """Verify AUTH_USER_MODEL, roles, fields, and manager validation."""

    def test_auth_user_model_is_configured(self) -> None:
        assert settings.AUTH_USER_MODEL == "accounts.User"
        assert get_user_model() is User

    def test_supported_roles_defined(self) -> None:
        assert User.Role.ADMIN == "ADMIN"
        assert User.Role.HR_MANAGER == "HR_MANAGER"
        assert User.Role.EMPLOYEE == "EMPLOYEE"

    def test_username_field_and_timestamps(self) -> None:
        assert User.USERNAME_FIELD == "email"
        assert User.REQUIRED_FIELDS == ["first_name", "last_name"]
        field_names = {f.name for f in User._meta.get_fields()}
        assert {"email", "role", "created_at", "updated_at"}.issubset(field_names)

    def test_user_string_and_full_name(self) -> None:
        user = User(
            email="kamalesh@example.com",
            first_name="Kamalesh",
            last_name="S",
            role=User.Role.ADMIN,
        )
        assert str(user) == "kamalesh@example.com (ADMIN)"
        assert user.full_name == "Kamalesh S"

    def test_create_user_requires_email(self) -> None:
        with pytest.raises(ValueError, match="email address is required"):
            User.objects.create_user(email="", password="StrongPassword123!")

    def test_create_superuser_validates_flags_and_password(self) -> None:
        with pytest.raises(ValueError, match="is_staff=True"):
            User.objects.create_superuser(
                email="admin@example.com",
                password="StrongPassword123!",
                is_staff=False,
            )

        with pytest.raises(ValueError, match="is_superuser=True"):
            User.objects.create_superuser(
                email="admin@example.com",
                password="StrongPassword123!",
                is_superuser=False,
            )

        with pytest.raises(ValueError, match="must have a password"):
            User.objects.create_superuser(email="admin@example.com", password=None)


@pytest.mark.django_db
class TestCustomUserDatabase:
    """Database-dependent tests verifying custom User persistence on PostgreSQL."""

    def test_create_user_persists_normalized_email_and_hashed_password(self) -> None:
        user = User.objects.create_user(
            email="  Employee.One@Example.COM ",
            password="StrongPassword123!",
            first_name="Employee",
            last_name="One",
            role=User.Role.HR_MANAGER,
        )

        fetched = User.objects.get(pk=user.pk)
        assert fetched.email == "employee.one@example.com"
        assert fetched.role == User.Role.HR_MANAGER
        assert fetched.is_active is True
        assert fetched.is_staff is False
        assert fetched.check_password("StrongPassword123!") is True

    def test_create_superuser_persists_admin_role(self) -> None:
        admin = User.objects.create_superuser(
            email="admin@example.com",
            password="AdminPassword123!",
            first_name="Kamalesh",
            last_name="S",
        )

        assert admin.role == User.Role.ADMIN
        assert admin.is_staff is True
        assert admin.is_superuser is True

    def test_duplicate_email_raises_integrity_error(self) -> None:
        User.objects.create_user(
            email="dup@example.com",
            password="StrongPassword123!",
        )
        with pytest.raises(IntegrityError):
            User.objects.create(
                email="dup@example.com",
                password="StrongPassword123!",
            )
