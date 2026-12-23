"""
============================================
FILE: portal/urls.py
PURPOSE: App-level URL routes for BUBT Bus Portal
AUTHOR: Maksura Jahan Likhon (ID: 20324103254) - Team Lead & Backend Architect
CONTRIBUTOR: Grace Pranto Bairagee (ID: 20234103237) - GPS routes
============================================
"""
from django.urls import path
from . import views

app_name = 'portal'

urlpatterns = [
    # ============================================
    # MAIN PAGES
    # AUTHOR: Maksura Jahan Likhon
    # ============================================
    path('', views.home, name='home'),
    path('gps-sender/', views.gps_sender_page, name='gps_sender'),

    # ============================================
    # AUTHENTICATION APIs
    # AUTHOR: Maksura Jahan Likhon
    # ============================================
    path('api/auth/login/', views.api_login, name='api_login'),
    path('api/auth/register/', views.api_register, name='api_register'),
    path('api/auth/logout/', views.api_logout, name='api_logout'),
    path('api/auth/session/', views.api_session, name='api_session'),

    # ============================================
    # DATA APIs (Buses, Schedules, Notices)
    # AUTHOR: Ashik Roy + Maksura Jahan Likhon
    # ============================================
    path('api/buses/', views.api_buses, name='api_buses'),
    path('api/schedules/', views.api_schedules, name='api_schedules'),
    path('api/schedules/manage/', views.api_schedule_manage, name='api_schedule_create'),
    path('api/schedules/manage/<int:schedule_id>/', views.api_schedule_manage, name='api_schedule_delete'),
    path('api/notices/', views.api_notices, name='api_notices'),
    path('api/notices/create/', views.api_notice_create, name='api_notice_create'),
    path('api/notices/<int:notice_id>/delete/', views.api_notice_delete, name='api_notice_delete'),

    # ============================================
    # COMPLAINT APIs
    # AUTHOR: Maksura Jahan Likhon
    # ============================================
    path('api/complaints/', views.api_complaints_list, name='api_complaints_list'),
    path('api/complaints/submit/', views.api_complaint_submit, name='api_complaint_submit'),
    path('api/complaints/<int:complaint_id>/status/', views.api_complaint_update_status, name='api_complaint_status'),

    # ============================================
    # GPS / REAL-TIME APIs
    # AUTHOR: Grace Pranto Bairagee
    # ============================================
    path('api/gps/update/', views.api_gps_update, name='api_gps_update'),
    path('api/gps/live/', views.api_gps_live, name='api_gps_live'),
    path('api/driver/auth/', views.api_driver_auth, name='api_driver_auth'),
    path('api/gps/reset/', views.api_gps_reset, name='api_gps_reset'),

    # ============================================
    # CREDITS / TEAM
    # AUTHOR: Maksura Jahan Likhon
    # ============================================
    path('api/credits/', views.api_credits, name='api_credits'),
]
