"""
============================================
FILE: bubt_portal/settings.py
PURPOSE: Django project configuration
AUTHOR: Maksura Jahan Likhon Likhon (ID: 20324103254) - Team Lead & Backend Architect
CONTRIBUTORS:
  - Afroza Hoque Rimu (ID: 20234103239) - Middleware registration & security settings
============================================
"""
from pathlib import Path

# ============================================
# BASE DIRECTORY
# ============================================
BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================
# SECURITY SETTINGS
# AUTHOR: Maksura Jahan Likhon 
# ============================================
SECRET_KEY = 'django-insecure-bubt-bus-portal-dev-key-change-in-production-2024'
DEBUG = True
ALLOWED_HOSTS = ['bubtbusportal.pythonanywhere.com', '127.0.0.1', 'localhost']

# ============================================
# APPLICATION DEFINITION
# AUTHOR: Maksura Jahan Likhon Likhon
# ============================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Local apps
    'portal',
]

# ============================================
# MIDDLEWARE CONFIGURATION
# AUTHOR: Maksura Jahan Likhon Likhon
# CONTRIBUTOR: Afroza Hoque Rimu - Custom request logger middleware
# ============================================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
    # Custom middleware by Rimu (QA & Integration)
    'portal.middleware.RequestLoggerMiddleware',
]

ROOT_URLCONF = 'bubt_portal.urls'

# ============================================
# TEMPLATES CONFIGURATION
# AUTHOR: Maksura Jahan Likhon 
# ============================================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'bubt_portal.wsgi.application'

# ============================================
# DATABASE CONFIGURATION (SQLite)
# AUTHOR: Ashik Roy (ID: 20234103268) - Database Specialist
# ============================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ============================================
# PASSWORD VALIDATION
# AUTHOR: Afroza Hoque Rimu (ID: 20234103239) - QA & Validation
# ============================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 6}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ============================================
# INTERNATIONALIZATION
# ============================================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Asia/Dhaka'
USE_I18N = True
USE_TZ = True

# ============================================
# STATIC & MEDIA FILES
# AUTHOR: Nahid Hassan (ID: 20234103211) - Frontend Developer
# ============================================
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ============================================
# DEFAULT PRIMARY KEY FIELD TYPE
# ============================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ============================================
# AUTHENTICATION REDIRECTS
# AUTHOR: Maksura Jahan Likhon Likhon
# ============================================
LOGIN_URL = '/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'

# ============================================
# SESSION SETTINGS
# AUTHOR: Afroza Hoque Rimu - Security configuration
# ============================================
SESSION_COOKIE_AGE = 86400  # 24 hours
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# ============================================
# DRIVER PORTAL SETTINGS
# AUTHOR: Grace Pranto Bairagee - Driver auth
# ============================================
DRIVER_PASSWORD = 'bubt2024'  # Shared password for all bus drivers

# ============================================
# CUSTOM USER MODEL
# AUTHOR: Ashik Roy - Override default User
# ============================================
AUTH_USER_MODEL = 'portal.User'
