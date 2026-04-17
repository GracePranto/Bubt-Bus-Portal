"""
============================================
FILE: portal/models.py
PURPOSE: Database model definitions for BUBT Bus Portal
AUTHOR: Ashik Roy (ID: 20234103268) - Database Specialist
CONTRIBUTORS:
  - Maksura Jahan Likhon (ID: 20324103254) - User model design review
  - Afroza Hoque Rimu (ID: 20234103239) - Field validators
============================================
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.utils import timezone


# ============================================
# CUSTOM USER MODEL
# Extends Django's built-in User to support Student/Admin roles
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Maksura Jahan Likhon - Role choices structure
# ============================================
class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('admin', 'Admin'),
    )
    
    # University ID validator (Rimu's contribution)
    university_id_validator = RegexValidator(
        regex=r'^[A-Z0-9]{6,15}$',
        message='University ID must be 6-15 characters (letters/numbers only)'
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    university_id = models.CharField(
        max_length=15,
        unique=True,
        validators=[university_id_validator],
        help_text='Student ID or Admin ID'
    )
    full_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Use university_id as the login identifier
    USERNAME_FIELD = 'username'  # Keep username for Django compatibility
    REQUIRED_FIELDS = ['email', 'university_id', 'role']
    
    def __str__(self):
        return f"{self.university_id} ({self.get_role_display()})"
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'


# ============================================
# BUS MODEL
# Stores info for each of the 5 BUBT buses
# AUTHOR: Ashik Roy
# ============================================
class Bus(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('maintenance', 'Under Maintenance'),
        ('offline', 'Offline'),
    )
    
    name = models.CharField(max_length=50, unique=True)
    route_description = models.TextField(help_text='Human-readable route summary')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='active')
    
    # Current live location (updated by GPS sender)
    current_lat = models.FloatField(null=True, blank=True)
    current_lng = models.FloatField(null=True, blank=True)
    last_updated = models.DateTimeField(null=True, blank=True)
    
    # Visual identifier for the map
    color_hex = models.CharField(
        max_length=7,
        default='#1E40AF',
        help_text='Hex color for map marker (e.g. #FF5733)'
    )
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


# ============================================
# ROUTE STOP MODEL
# Each bus has multiple ordered stops with coordinates
# AUTHOR: Ashik Roy
# ============================================
class RouteStop(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='stops')
    stop_name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    order = models.PositiveIntegerField(help_text='Order of stop in route (0 = first)')
    
    def __str__(self):
        return f"{self.bus.name} - {self.stop_name} (#{self.order})"
    
    class Meta:
        ordering = ['bus', 'order']
        unique_together = ('bus', 'order')


# ============================================
# SCHEDULE MODEL
# Departure times for each bus
# AUTHOR: Ashik Roy
# ============================================
class Schedule(models.Model):
    DAY_CHOICES = (
        ('SAT', 'Saturday'),
        ('SUN', 'Sunday'),
        ('MON', 'Monday'),
        ('TUE', 'Tuesday'),
        ('WED', 'Wednesday'),
        ('THU', 'Thursday'),
    )
    
    DIRECTION_CHOICES = (
        ('to_campus', 'To Campus'),
        ('from_campus', 'From Campus'),
    )
    
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='schedules')
    departure_time = models.TimeField()
    direction = models.CharField(max_length=15, choices=DIRECTION_CHOICES)
    days = models.CharField(
        max_length=50,
        default='SAT,SUN,MON,TUE,WED,THU',
        help_text='Comma-separated day codes'
    )
    
    def __str__(self):
        return f"{self.bus.name} - {self.departure_time} ({self.get_direction_display()})"
    
    class Meta:
        ordering = ['bus', 'departure_time']


# ============================================
# NOTICE MODEL
# Admin-posted announcements
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - Title length validation
# ============================================
class Notice(models.Model):
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )
    
    title = models.CharField(
        max_length=200,
        validators=[MinLengthValidator(5)]
    )
    content = models.TextField(validators=[MinLengthValidator(10)])
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    posted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='notices'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"[{self.get_priority_display()}] {self.title}"
    
    class Meta:
        ordering = ['-created_at']


# ============================================
# COMPLAINT MODEL
# Student-submitted feedback/complaints
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - Status workflow
# ============================================
class Complaint(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('reviewing', 'Under Review'),
        ('resolved', 'Resolved'),
        ('dismissed', 'Dismissed'),
    )
    
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='complaints'
    )
    subject = models.CharField(
        max_length=200,
        validators=[MinLengthValidator(5)]
    )
    message = models.TextField(validators=[MinLengthValidator(10)])
    related_bus = models.ForeignKey(
        Bus,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='complaints'
    )
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.student.university_id} - {self.subject}"
    
    class Meta:
        ordering = ['-created_at']


# ============================================
# GPS LOG MODEL
# Stores GPS coordinate history from paired phones
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Grace Pranto Bairagee (ID: 20234103237) - Real-time data structure
# ============================================
class GPSLog(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='gps_logs')
    latitude = models.FloatField()
    longitude = models.FloatField()
    accuracy = models.FloatField(null=True, blank=True, help_text='GPS accuracy in meters')
    speed = models.FloatField(null=True, blank=True, help_text='Speed in m/s')
    timestamp = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.bus.name} @ {self.timestamp.strftime('%H:%M:%S')}"
    
    class Meta:
        ordering = ['-timestamp']
