# Django AuthZ Demo

This project is a minimal Django + DRF demonstration of a custom authentication (JWT) and
authorization (RBAC with resource-level permissions) system.

## Quickstart

1. Create a virtualenv and install requirements:
```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Apply migrations and run server:
```
python manage.py migrate
python manage.py runserver
```

3. Endpoints:
- POST /api/auth/register/  -> register
- POST /api/auth/login/     -> login (returns access+refresh)
- POST /api/auth/logout/    -> revoke current token
- POST /api/auth/refresh/   -> exchange refresh for new tokens
- GET/PUT/DELETE /api/profile/
- Admin endpoints for roles/permissions/resources available under /api/

Notes:
- This demo uses sqlite and DEBUG=True. For production use Postgres, secure SECRET_KEY, HTTPS and proper password policies.
