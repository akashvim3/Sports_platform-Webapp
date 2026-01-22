"""
Test settings for Sports Platform
"""
from .settings import *

# Override for testing
TESTING = True

# Use SQLite for testing
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Disable channels for testing
if 'channels' in INSTALLED_APPS:
    INSTALLED_APPS.remove('channels')

# Remove ASGI application
# ASGI_APPLICATION = None

# Allow test server
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver']

# Disable middleware that might cause issues in tests
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Simplified password validators for testing
AUTH_PASSWORD_VALIDATORS = []