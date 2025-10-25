from django.db import models
from django.utils import timezone

class AppUser(models.Model):
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=255)
    first_name = models.CharField(max_length=150, blank=True, null=True)
    last_name = models.CharField(max_length=150, blank=True, null=True)
    middle_name = models.CharField(max_length=150, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email

class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Permission(models.Model):
    code = models.CharField(max_length=50, unique=True)  # read, create, update, delete
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.code

class Resource(models.Model):
    name = models.CharField(max_length=100, unique=True)  # project, user_profile, *

    def __str__(self):
        return self.name

class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('role', 'permission', 'resource')

class UserRole(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    ttl = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('user', 'role')

class AuthToken(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE)
    jti = models.CharField(max_length=255, unique=True)
    token_type = models.CharField(max_length=20)  # access / refresh
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(blank=True, null=True)
    revoked = models.BooleanField(default=False)
