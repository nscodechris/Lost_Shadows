"""Private home-server settings. Development settings remain unchanged."""
from .settings import *
from django.core.exceptions import ImproperlyConfigured

DEBUG = False
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if len(SECRET_KEY) < 50 or SECRET_KEY.startswith("local-development"):
    raise ImproperlyConfigured("Set a unique server-only DJANGO_SECRET_KEY (50+ characters).")
HOST = os.environ.get("LOSTSHADOWS_HOST", "").strip()
PORT = int(os.environ.get("LOSTSHADOWS_HTTPS_PORT", "8444"))
if not HOST.endswith(".ts.net") or any(c in HOST for c in "/: ,"):
    raise ImproperlyConfigured("Set LOSTSHADOWS_HOST to the server's full Tailscale DNS name.")
ALLOWED_HOSTS = [HOST, "127.0.0.1", "localhost"]
ORIGIN = "https://" + HOST + (f":{PORT}" if PORT != 443 else "")
CSRF_TRUSTED_ORIGINS = [ORIGIN]
# Tailscale Serve is the trusted edge; Docker publishes only on loopback.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SECURE_REDIRECT_EXEMPT = [r"^healthz/$"]
SESSION_COOKIE_NAME = "lostshadows_sessionid"
CSRF_COOKIE_NAME = "lostshadows_csrftoken"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
# Do not configure HSTS across a hostname shared by other applications.
SECURE_HSTS_SECONDS = 0
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3",
    "NAME": Path(os.environ.get("LOSTSHADOWS_DB", "/data/db.sqlite3")),
    "OPTIONS": {"timeout": 30}}}
MIDDLEWARE = list(MIDDLEWARE)
MIDDLEWARE.insert(0, "lost_shadows.production_views.ValidateHostMiddleware")
MIDDLEWARE.insert(2, "whitenoise.middleware.WhiteNoiseMiddleware")
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}
ROOT_URLCONF = "lost_shadows.production_urls"
