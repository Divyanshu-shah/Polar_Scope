"""
Django settings for Polar Science Portal.

MongoDB-only configuration. No SQLite, no relational database.
All auth, sessions, and content stored in MongoDB via PyMongo.
"""
import os
import sys
from pathlib import Path
from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent

# Add apps/ directory to sys.path for clean imports
sys.path.insert(0, str(BASE_DIR / 'apps'))

# -----------------------------------------------------------------
# Security
# -----------------------------------------------------------------
SECRET_KEY = config('DJANGO_SECRET_KEY', default='insecure-dev-key-change-me')
DEBUG = config('DJANGO_DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('DJANGO_ALLOWED_HOSTS', default='localhost,127.0.0.1,testserver,*.onrender.com', cast=Csv())
CSRF_TRUSTED_ORIGINS = [
    'https://*.onrender.com',
    'http://localhost:8080',
    'http://127.0.0.1:8080',
]
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# -----------------------------------------------------------------
# MongoDB
# -----------------------------------------------------------------
MONGO_URI = config('MONGO_URI', default='mongodb://localhost:27017')
MONGO_DB_NAME = config('MONGO_DB_NAME', default='polar_science_portal')

# -----------------------------------------------------------------
# Application definition
# -----------------------------------------------------------------
INSTALLED_APPS = [
    # Django core — only the parts that don't require a relational DB
    'django.contrib.staticfiles',
    'django.contrib.humanize',
    # Project apps (inside apps/)
    'apps.core',
    'apps.accounts',
    'apps.repository',
    'apps.outreach',
    'apps.media_gallery',
    'apps.news',
    'apps.dashboard',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Custom MongoDB session middleware — loaded after CSRF
    'apps.accounts.middleware.MongoSessionMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.template.context_processors.static',
                'django.template.context_processors.media',
                'apps.core.context_processors.global_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# -----------------------------------------------------------------
# No DATABASES setting — we use MongoDB exclusively via PyMongo
# -----------------------------------------------------------------
DATABASES = {}

# -----------------------------------------------------------------
# Static files
# -----------------------------------------------------------------
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedStaticFilesStorage'
WHITENOISE_MANIFEST_STRICT = False

# -----------------------------------------------------------------
# Media / uploads
# -----------------------------------------------------------------
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / config('MEDIA_ROOT', default='media')
MAX_UPLOAD_SIZE_MB = config('MAX_UPLOAD_SIZE_MB', default=50, cast=int)
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024

# -----------------------------------------------------------------
# Session settings (used by our custom MongoDB session middleware)
# -----------------------------------------------------------------
SESSION_COOKIE_NAME = 'polar_session'
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7  # 7 days
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_SECURE = not DEBUG

# -----------------------------------------------------------------
# Security headers
# -----------------------------------------------------------------
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# -----------------------------------------------------------------
# Internationalization
# -----------------------------------------------------------------
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# -----------------------------------------------------------------
# Email Configuration (Resend HTTPS API + SMTP Fallback)
# -----------------------------------------------------------------
RESEND_API_KEY = config('RESEND_API_KEY', default='').strip()
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_USE_SSL = config('EMAIL_USE_SSL', default=False, cast=bool)
EMAIL_TIMEOUT = config('EMAIL_TIMEOUT', default=10, cast=int)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='').strip()
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='').replace(' ', '').strip()
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='Polar Scope <onboarding@resend.dev>')
ADMIN_EMAIL = config('ADMIN_EMAIL', default='shahdivyanshu5009@gmail.com').strip()

# -----------------------------------------------------------------
# Logging
# -----------------------------------------------------------------
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
        'polar': {
            'handlers': ['console'],
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': False,
        },
    },
}
