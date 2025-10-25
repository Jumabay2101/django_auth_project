from rest_framework.permissions import BasePermission
from .models import Resource, Permission, RolePermission, UserRole
from django.db.models import Q
from django.utils import timezone

def user_has_permission(user, resource_name, permission_code):
    try:
        resource = Resource.objects.get(name=resource_name)
    except Resource.DoesNotExist:
        return False
    try:
        perm = Permission.objects.get(code=permission_code)
    except Permission.DoesNotExist:
        return False
    wildcard = Resource.objects.filter(name='*').first()
    user_roles = UserRole.objects.filter(user=user)
    role_ids = [ur.role_id for ur in user_roles]
    if not role_ids:
        return False
    q = RolePermission.objects.filter(role_id__in=role_ids, permission=perm).filter(Q(resource=resource) | Q(resource=wildcard))
    return q.exists()

class HasPermission(BasePermission):
    def __init__(self, resource_name=None, permission_code=None):
        self.resource_name = resource_name
        self.permission_code = permission_code

    def has_permission(self, request, view):
        user = getattr(request, 'user', None)
        if not user or not hasattr(user, 'id'):
            return False
        return user_has_permission(user, self.resource_name, self.permission_code)
