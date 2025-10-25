from django.urls import path
from .views import RegisterView, LoginView, LogoutView, RefreshView, ProfileView, RoleListCreate, PermissionListCreate, ResourceListCreate, RolePermissionCreate, UserRoleCreate, MockProjectsView

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/refresh/', RefreshView.as_view(), name='refresh'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('roles/', RoleListCreate.as_view(), name='roles'),
    path('permissions/', PermissionListCreate.as_view(), name='permissions'),
    path('resources/', ResourceListCreate.as_view(), name='resources'),
    path('role-permissions/', RolePermissionCreate.as_view(), name='role_permissions'),
    path('user-roles/', UserRoleCreate.as_view(), name='user_roles'),
    path('mock/projects/', MockProjectsView.as_view(), name='mock_projects'),
]
