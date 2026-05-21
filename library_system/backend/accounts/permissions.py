"""accounts/permissions.py — Role-based permission classes"""
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role_name == 'admin')


class IsStaffOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.role_name in ('admin', 'staff'))


class IsAnyRole(BasePermission):
    """Authenticated user with any role"""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role_name)
