from django.contrib import admin
from .models import AppUser, Role, Permission, Resource, RolePermission, UserRole, AuthToken

admin.site.register(AppUser)
admin.site.register(Role)
admin.site.register(Permission)
admin.site.register(Resource)
admin.site.register(RolePermission)
admin.site.register(UserRole)
admin.site.register(AuthToken)
