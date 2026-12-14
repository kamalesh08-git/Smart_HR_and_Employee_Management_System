"""Role-based access control (RBAC) permission classes."""

from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    """Base permission that checks whether the authenticated user has one of allowed_roles."""

    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_superuser:
            return True
        return getattr(user, "role", None) in self.allowed_roles


class IsAdmin(HasRole):
    """Allows access only to users with the Administrator role."""

    allowed_roles = ("ADMIN",)


class IsHRManager(HasRole):
    """Allows access only to users with the HR Manager role."""

    allowed_roles = ("HR_MANAGER",)


class IsEmployee(HasRole):
    """Allows access only to users with the Employee role."""

    allowed_roles = ("EMPLOYEE",)


class IsAdminOrHRManager(HasRole):
    """Allows access to Administrators or HR Managers."""

    allowed_roles = ("ADMIN", "HR_MANAGER")


class IsOwnerOrAdminOrHRManager(BasePermission):
    """Object-level permission allowing owners, HR Managers, or Administrators."""

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        return bool(user and user.is_authenticated and user.is_active)

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if user.is_superuser or getattr(user, "role", None) in ("ADMIN", "HR_MANAGER"):
            return True
        owner = getattr(obj, "user", obj)
        return owner == user
