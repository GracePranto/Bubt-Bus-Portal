"""
============================================
FILE: portal/forms.py
PURPOSE: Form definitions with validation logic
AUTHOR: Maksura Jahan Likhon (ID: 20324103254) - Form structure
CONTRIBUTOR: Afroza Hoque Rimu (ID: 20234103239) - Validation rules & error messages
============================================
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import User, Complaint, Notice, Schedule


# ============================================
# LOGIN FORM
# AUTHOR: Maksura Jahan Likhon
# CONTRIBUTOR: Afroza Hoque Rimu - Field validation messages
# ============================================
class LoginForm(forms.Form):
    university_id = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your Student/Admin ID',
            'class': 'form-input',
            'autocomplete': 'username',
        }),
        error_messages={
            'required': 'University ID is required',
            'max_length': 'ID cannot exceed 15 characters',
        }
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter your password',
            'class': 'form-input',
            'autocomplete': 'current-password',
        }),
        error_messages={'required': 'Password is required'}
    )

    # ----- Validation by Rimu -----
    def clean_university_id(self):
        uid = self.cleaned_data.get('university_id', '').strip().upper()
        if len(uid) < 6:
            raise ValidationError('University ID must be at least 6 characters')
        return uid


# ============================================
# REGISTRATION FORM
# AUTHOR: Maksura Jahan Likhon
# CONTRIBUTOR: Afroza Hoque Rimu - Cross-field validation & sanitization
# ============================================
class RegistrationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Create password (min 6 chars)',
            'class': 'form-input',
        }),
        min_length=6,
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm password',
            'class': 'form-input',
        }),
    )

    class Meta:
        model = User
        fields = ['university_id', 'full_name', 'email', 'phone', 'role']
        widgets = {
            'university_id': forms.TextInput(attrs={
                'placeholder': 'Your Student/Admin ID',
                'class': 'form-input',
            }),
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Full Name',
                'class': 'form-input',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Email Address',
                'class': 'form-input',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Phone (optional)',
                'class': 'form-input',
            }),
            'role': forms.Select(attrs={'class': 'form-input'}),
        }

    # ----- Validation by Rimu -----
    def clean_university_id(self):
        uid = self.cleaned_data.get('university_id', '').strip().upper()
        if User.objects.filter(university_id=uid).exists():
            raise ValidationError('This ID is already registered')
        if len(uid) < 6:
            raise ValidationError('ID must be at least 6 characters')
        return uid

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already in use')
        return email

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get('password')
        pw_confirm = cleaned.get('password_confirm')
        if pw and pw_confirm and pw != pw_confirm:
            raise ValidationError({'password_confirm': 'Passwords do not match'})
        return cleaned


# ============================================
# COMPLAINT FORM
# AUTHOR: Maksura Jahan Likhon
# CONTRIBUTOR: Afroza Hoque Rimu - Min length validation
# ============================================
class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['subject', 'message', 'related_bus']
        widgets = {
            'subject': forms.TextInput(attrs={
                'placeholder': 'Brief subject of complaint',
                'class': 'form-input',
            }),
            'message': forms.Textarea(attrs={
                'placeholder': 'Describe your issue in detail...',
                'class': 'form-input',
                'rows': 5,
            }),
            'related_bus': forms.Select(attrs={'class': 'form-input'}),
        }

    def clean_subject(self):
        subj = self.cleaned_data.get('subject', '').strip()
        if len(subj) < 5:
            raise ValidationError('Subject must be at least 5 characters')
        return subj

    def clean_message(self):
        msg = self.cleaned_data.get('message', '').strip()
        if len(msg) < 10:
            raise ValidationError('Message must be at least 10 characters')
        return msg


# ============================================
# NOTICE FORM (Admin only)
# AUTHOR: Maksura Jahan Likhon
# ============================================
class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ['title', 'content', 'priority']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Notice title',
                'class': 'form-input',
            }),
            'content': forms.Textarea(attrs={
                'placeholder': 'Notice content...',
                'class': 'form-input',
                'rows': 5,
            }),
            'priority': forms.Select(attrs={'class': 'form-input'}),
        }


# ============================================
# SCHEDULE FORM (Admin only)
# AUTHOR: Maksura Jahan Likhon
# ============================================
class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ['bus', 'departure_time', 'direction', 'days']
        widgets = {
            'bus': forms.Select(attrs={'class': 'form-input'}),
            'departure_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-input',
            }),
            'direction': forms.Select(attrs={'class': 'form-input'}),
            'days': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g. SAT,SUN,MON',
            }),
        }
