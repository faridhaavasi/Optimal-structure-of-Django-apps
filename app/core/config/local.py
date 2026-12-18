"""
Local development settings for core project.
Use this for development on your local machine.
"""

from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1', '[::1]'])

# Development-specific apps
INSTALLED_APPS += [
    # Add development tools here if needed
    # 'debug_toolbar',
]

# Development-specific middleware
MIDDLEWARE += [
    # Add development middleware here if needed
    # 'debug_toolbar.middleware.DebugToolbarMiddleware',
]

# Internal IPs for debug toolbar
INTERNAL_IPS = [
    '127.0.0.1',
]

# Database
# For local development, you can use SQLite or override with .env
DATABASES = {
    'default': env.db('DATABASE_URL', default=f'sqlite:///{BASE_DIR / "db.sqlite3"}')
}

# Cache Settings (Override base settings for local development)
# You can use Redis by setting REDIS_URL in .env
# Example: REDIS_URL=redis://localhost:6379/1
if env('REDIS_URL', default=None):
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': env('REDIS_URL'),
        }
    }
# Otherwise, use LocMemCache (already configured in base.py)

# Disable some security features for local development
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False

# Email backend for local development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
