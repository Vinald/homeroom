from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .base import ALLOWED_HOSTS, DATABASES, MIDDLEWARE, REST_FRAMEWORK, SECRET_KEY, env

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

# A file-based cache is shared by every gunicorn worker in the container, so
# rate limits (login, contact form) count across workers instead of per
# process, without needing Redis or a cache table.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": "/tmp/homeroom-cache",
    }
}

# The app sits behind a reverse proxy (the bundled Caddy service, or a
# client's own) that terminates TLS and sets X-Forwarded-Proto/-For.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# How many proxies sit in front of Django; DRF uses it to read the real
# client IP from X-Forwarded-For for rate limiting. 1 = just the bundled
# Caddy. Add one for each extra proxy/load balancer in front of it.
REST_FRAMEWORK = {**REST_FRAMEWORK, "NUM_PROXIES": env.int("DJANGO_NUM_PROXIES", default=1)}

SECURE_SSL_REDIRECT = env.bool("DJANGO_SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# HSTS applies to this host only by default. includeSubDomains/preload would
# also force HTTPS on every other subdomain of the client's domain, which a
# school may not control, so they're opt-in.
SECURE_HSTS_SECONDS = env.int("DJANGO_SECURE_HSTS_SECONDS", default=31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = env.bool("DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS", default=False)
SECURE_HSTS_PRELOAD = env.bool("DJANGO_SECURE_HSTS_PRELOAD", default=False)

# Django only logs to the console when DEBUG=True by default, so without
# this, production errors (500 tracebacks) never reach `docker compose logs`.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plain": {"format": "{asctime} {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "plain"},
    },
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        "django": {"handlers": ["console"], "level": env("DJANGO_LOG_LEVEL", default="INFO"), "propagate": False},
    },
}

DEV_DEFAULT_SECRET_KEY = "django-insecure-dev-only-change-me"

if SECRET_KEY == DEV_DEFAULT_SECRET_KEY:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY is still set to the development default. Set a "
        "real, unique secret key via the DJANGO_SECRET_KEY environment "
        "variable before running with DEBUG=False."
    )

if DATABASES["default"]["PASSWORD"] in ("", "school_mgmt"):
    raise ImproperlyConfigured(
        "POSTGRES_PASSWORD is empty or still the development default. Set a "
        "real database password in backend/.env before running in production."
    )

if not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "DJANGO_ALLOWED_HOSTS is empty. Set it to the deployment's real "
        "hostname(s) via the DJANGO_ALLOWED_HOSTS environment variable "
        "before running with DEBUG=False."
    )
