from rest_framework.permissions import BasePermission
from apps.accounts.models import Role


def get_user_role(user):
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser:
        return Role.SUPER_ADMIN
    return user.role_name


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) == Role.SUPER_ADMIN


class IsHRAdminOrSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) in (Role.SUPER_ADMIN, Role.HR_ADMIN)


class IsManagerOrAbove(BasePermission):
    def has_permission(self, request, view):
        return get_user_role(request.user) in (Role.SUPER_ADMIN, Role.HR_ADMIN, Role.MANAGER)


class IsAdminOrReadOnly(BasePermission):
    """Allow read access to authenticated users, write access only to HR/Super Admin."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return get_user_role(request.user) in (Role.SUPER_ADMIN, Role.HR_ADMIN)

