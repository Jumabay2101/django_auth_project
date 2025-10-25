from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from .serializers import RegisterSerializer, UserSerializer, RoleSerializer, PermissionSerializer, ResourceSerializer, RolePermissionSerializer, UserRoleSerializer
from .models import AppUser, Role, Permission, Resource, RolePermission, UserRole, AuthToken
from django.contrib.auth.hashers import make_password, check_password
from .utils import create_tokens_for_user
from .authentication import JWTAuthentication
from .permissions import HasPermission, user_has_permission
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if AppUser.objects.filter(email=data['email']).exists():
            return Response({'error':'email already registered'}, status=status.HTTP_400_BAD_REQUEST)
        user = AppUser.objects.create(
            email=data['email'],
            password_hash=make_password(data['password']),
            first_name=data.get('first_name'),
            last_name=data.get('last_name')
        )
        return Response({'id': user.id, 'email': user.email}, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        if not email or not password:
            return Response({'error':'email and password required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = AppUser.objects.get(email=email)
        except AppUser.DoesNotExist:
            return Response({'error':'invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        if not check_password(password, user.password_hash):
            return Response({'error':'invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_active:
            return Response({'error':'user inactive'}, status=status.HTTP_403_FORBIDDEN)
        tokens = create_tokens_for_user(user)
        return Response(tokens)

class LogoutView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token_obj = request.auth
        # revoke all tokens for user or only this token; here we revoke current token
        token_obj.revoked = True
        token_obj.save()
        return Response(status=status.HTTP_204_NO_CONTENT)

class RefreshView(APIView):
    def post(self, request):
        refresh = request.data.get('refresh')
        if not refresh:
            return Response({'error':'refresh token required'}, status=status.HTTP_400_BAD_REQUEST)
        import jwt
        from django.conf import settings
        try:
            payload = jwt.decode(refresh, settings.SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            return Response({'error':'refresh expired'}, status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidTokenError:
            return Response({'error':'invalid token'}, status=status.HTTP_401_UNAUTHORIZED)
        jti = payload.get('jti')
        try:
            token_obj = AuthToken.objects.get(jti=jti, revoked=False, token_type='refresh')
        except AuthToken.DoesNotExist:
            return Response({'error':'refresh revoked or not found'}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            user = AppUser.objects.get(id=payload['sub'])
        except AppUser.DoesNotExist:
            return Response({'error':'user not found'}, status=status.HTTP_401_UNAUTHORIZED)
        # create new access token
        tokens = create_tokens_for_user(user)
        return Response(tokens)

class ProfileView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        user = request.user
        data = request.data
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        if data.get('password'):
            user.password_hash = make_password(data['password'])
        user.save()
        return Response({'status':'updated'})

    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save()
        # revoke all tokens
        AuthToken.objects.filter(user=user).update(revoked=True)
        return Response(status=status.HTTP_204_NO_CONTENT)

# Admin-only CRUD endpoints for roles/permissions/resources
class RoleListCreate(generics.ListCreateAPIView):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = []  # we'll check inside for admin role

    def dispatch(self, request, *args, **kwargs):
        # quick admin check: user must have wildcard '*' and 'create'/'read' etc OR be assigned role 'admin'
        user = getattr(request, 'user', None)
        if request.method != 'GET':
            if not user or not user_has_permission(user, '*', 'create'):
                return Response({'detail':'forbidden'}, status=403)
        else:
            if user and not user_has_permission(user, '*', 'read'):
                return Response({'detail':'forbidden'}, status=403)
        return super().dispatch(request, *args, **kwargs)

class PermissionListCreate(generics.ListCreateAPIView):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = []

    def dispatch(self, request, *args, **kwargs):
        user = getattr(request, 'user', None)
        if request.method != 'GET':
            if not user or not user_has_permission(user, '*', 'create'):
                return Response({'detail':'forbidden'}, status=403)
        else:
            if user and not user_has_permission(user, '*', 'read'):
                return Response({'detail':'forbidden'}, status=403)
        return super().dispatch(request, *args, **kwargs)

class ResourceListCreate(generics.ListCreateAPIView):
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = []

    def dispatch(self, request, *args, **kwargs):
        user = getattr(request, 'user', None)
        if request.method != 'GET':
            if not user or not user_has_permission(user, '*', 'create'):
                return Response({'detail':'forbidden'}, status=403)
        else:
            if user and not user_has_permission(user, '*', 'read'):
                return Response({'detail':'forbidden'}, status=403)
        return super().dispatch(request, *args, **kwargs)

class RolePermissionCreate(generics.CreateAPIView):
    queryset = RolePermission.objects.all()
    serializer_class = RolePermissionSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = []

    def post(self, request, *args, **kwargs):
        user = getattr(request, 'user', None)
        if not user or not user_has_permission(user, '*', 'create'):
            return Response({'detail':'forbidden'}, status=403)
        return super().post(request, *args, **kwargs)

class UserRoleCreate(generics.CreateAPIView):
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = []

    def post(self, request, *args, **kwargs):
        user = getattr(request, 'user', None)
        if not user or not user_has_permission(user, '*', 'create'):
            return Response({'detail':'forbidden'}, status=403)
        return super().post(request, *args, **kwargs)

# Mock business objects
class MockProjectsView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = []

    def get(self, request):
        user = getattr(request, 'user', None)
        if not user:
            return Response({'detail':'unauthorized'}, status=401)
        if not user_has_permission(user, 'project', 'read'):
            return Response({'detail':'forbidden'}, status=403)
        projects = [
            {{'id': 1, 'name': 'Project A', 'owner_email': 'user1@example.com'}},
            {{'id': 2, 'name': 'Project B', 'owner_email': 'user2@example.com'}},
        ]
        return Response({'projects': projects})
