import jwt, uuid
from datetime import datetime, timedelta
from django.conf import settings
from .models import AuthToken, AppUser
from django.utils import timezone

JWT_SECRET = settings.SECRET_KEY
JWT_ALGO = 'HS256'
ACCESS_EXP = timedelta(minutes=60)
REFRESH_EXP = timedelta(days=7)

def create_tokens_for_user(user):
    now = datetime.utcnow()
    access_jti = str(uuid.uuid4())
    refresh_jti = str(uuid.uuid4())
    access_payload = {
        'sub': user.id,
        'email': user.email,
        'exp': now + ACCESS_EXP,
        'iat': now,
        'jti': access_jti,
        'typ': 'access'
    }
    refresh_payload = {
        'sub': user.id,
        'exp': now + REFRESH_EXP,
        'iat': now,
        'jti': refresh_jti,
        'typ': 'refresh'
    }
    access = jwt.encode(access_payload, JWT_SECRET, algorithm=JWT_ALGO)
    refresh = jwt.encode(refresh_payload, JWT_SECRET, algorithm=JWT_ALGO)
    # store JTIs
    AuthToken.objects.create(user=user, jti=access_jti, token_type='access', expires_at=timezone.now()+ACCESS_EXP)
    AuthToken.objects.create(user=user, jti=refresh_jti, token_type='refresh', expires_at=timezone.now()+REFRESH_EXP)
    return {'access': access, 'refresh': refresh}
