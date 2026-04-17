"""
============================================
FILE: portal/admin.py
PURPOSE: Django admin panel registrations and customization
AUTHOR: Ashik Roy (ID: 20234103268) - Database Specialist
CONTRIBUTOR: Afroza Hoque Rimu (ID: 20234103239) - Admin filters & search optimization
============================================
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Bus, RouteStop, Schedule, Notice, Complaint, GPSLog


# ============================================
# USER ADMIN
# AUTHOR: Ashik Roy
# ============================================
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'university_id', 'role', 'full_name', 'email', 'is_active')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'university_id', 'full_name', 'email')
    
    fieldsets = UserAdmin.fieldsets + (
        ('BUBT Info', {'fields': ('university_id', 'role', 'full_name', 'phone')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('BUBT Info', {'fields': ('university_id', 'role', 'full_name', 'phone', 'email')}),
    )


# ============================================
# ROUTE STOP INLINE
# Show stops directly inside Bus admin page
# AUTHOR: Ashik Roy
# ============================================
class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 1
    ordering = ('order',)


# ============================================
# BUS ADMIN
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - List filters
# ============================================
@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'current_lat', 'current_lng', 'last_updated')
    list_filter = ('status',)
    search_fields = ('name', 'route_description')
    inlines = [RouteStopInline]


# ============================================
# SCHEDULE ADMIN
# AUTHOR: Ashik Roy
# ============================================
@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('bus', 'departure_time', 'direction', 'days')
    list_filter = ('bus', 'direction')
    ordering = ('bus', 'departure_time')


# ============================================
# NOTICE ADMIN
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - Search & filter setup
# ============================================
@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'priority', 'posted_by', 'created_at', 'is_active')
    list_filter = ('priority', 'is_active', 'created_at')
    search_fields = ('title', 'content')
    date_hierarchy = 'created_at'


# ============================================
# COMPLAINT ADMIN
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - Status workflow filters
# ============================================
@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('subject', 'student', 'related_bus', 'status', 'created_at')
    list_filter = ('status', 'related_bus', 'created_at')
    search_fields = ('subject', 'message', 'student__university_id')
    date_hierarchy = 'created_at'


# ============================================
# GPS LOG ADMIN
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Grace Pranto Bairagee - Real-time monitoring view
# ============================================
@admin.register(GPSLog)
class GPSLogAdmin(admin.ModelAdmin):
    list_display = ('bus', 'latitude', 'longitude', 'speed', 'timestamp')
    list_filter = ('bus', 'timestamp')
    date_hierarchy = 'timestamp'
