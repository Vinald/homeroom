from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .base import ALLOWED_HOSTS, MIDDLEWARE, SECRET_KEY

DEBUG = False

# Whitenoise serves static files directly from the app container, right
# after SecurityMiddleware so it benefits from the security headers set
# below, and before anything else in the stack.
MIDDLEWARE = [*MIDDLEWARE]
MIDDLEWARE.insert(MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1, "whitenoise.middleware.WhiteNoiseMiddleware")

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# This app will typically sit behind a reverse proxy / load balancer at a
# client's site, terminating TLS in front of it.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

DEV_DEFAULT_SECRET_KEY = "django-insecure-dev-only-change-me"

if SECRET_KEY == DEV_DEFAULT_SECRET_KEY:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY is still set to the development default. Set a "
        "real, unique secret key via the DJANGO_SECRET_KEY environment "
        "variable before running with DEBUG=False."
    )

if not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "DJANGO_ALLOWED_HOSTS is empty. Set it to the deployment's real "
        "hostname(s) via the DJANGO_ALLOWED_HOSTS environment variable "
        "before running with DEBUG=False."
    )
