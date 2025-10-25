from rest_framework.authentication import BaseAuthentication
from rest_framework import exceptions
import jwt
from django.conf import settings
from .models import AppUser, AuthToken
from django.utils import timezone

class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        header = request.META.get('HTTP_AUTHORIZATION', '')
        if not header:
            return None
        parts = header.split()
        if len(parts) != 2:
            return None
        scheme, token = parts
        if scheme.lower() != 'bearer':
            return None
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Token expired')
        except jwt.InvalidTokenError:
            raise exceptions.AuthenticationFailed('Invalid token')
        jti = payload.get('jti')
        try:
            token_obj = AuthToken.objects.get(jti=jti, revoked=False)
        except AuthToken.DoesNotExist:
            raise exceptions.AuthenticationFailed('Token revoked or not found')
        try:
            user = AppUser.objects.get(id=payload['sub'])
        except AppUser.DoesNotExist:
            raise exceptions.AuthenticationFailed('User not found')
        if not user.is_active:
            raise exceptions.AuthenticationFailed('User inactive')
        return (user, token_obj)
