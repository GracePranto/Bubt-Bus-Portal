"""
============================================
FILE: portal/apps.py
PURPOSE: Django app configuration
AUTHOR: Maksura Jahan (ID: 20324103254) - Team Lead & Backend Architect
============================================
"""
from django.apps import AppConfig


class PortalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'portal'
    verbose_name = 'BUBT Bus Portal'
