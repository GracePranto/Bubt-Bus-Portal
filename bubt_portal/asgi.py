"""
============================================
FILE: bubt_portal/asgi.py
PURPOSE: ASGI config (for async support if needed)
AUTHOR: Maksura Jahan Likhon (ID: 20324103254) - Team Lead & Backend Architect
============================================
"""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bubt_portal.settings')
application = get_asgi_application()
