"""
============================================
FILE: bubt_portal/wsgi.py
PURPOSE: WSGI config for deployment
AUTHOR: Maksura Jahan Likhon (ID: 20324103254) - Team Lead & Backend Architect
============================================
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bubt_portal.settings')
application = get_wsgi_application()
