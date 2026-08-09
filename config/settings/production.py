from decouple import config, Csv
from .base import *  # noqa

DEBUG = False

# ---------------------------------------------------------------------------
# HTTPS / secure cookies / HSTS
# ---------------------------------------------------------------------------
SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", default=True, cast=bool)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"
CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", default="", cast=Csv())

# Cloud storage — flip DEFAULT_FILE_STORAGE in .env once S3/Cloudinary creds exist.
# Example for S3 (requires django-storages, not installed by default):
# STORAGES["default"]["BACKEND"] = "storages.backends.s3.S3Storage"
