"""
============================================
FILE: portal/views.py
PURPOSE: Backend view logic, authentication, and JSON API endpoints
AUTHOR: Maksura Jahan Likhon (ID: 20324103254) - Team Lead & Backend Architect
CONTRIBUTORS:
  - Ashik Roy (ID: 20234103268) - Database queries & API serializers
  - Grace Pranto Bairagee (ID: 20234103237) - GPS endpoints & realtime
  - Afroza Hoque Rimu (ID: 20234103239) - Error handling & validation
============================================
"""
import json
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST, require_GET
from django.utils import timezone
from .models import User, Bus, RouteStop, Schedule, Notice, Complaint, GPSLog
from .forms import LoginForm, RegistrationForm, ComplaintForm, NoticeForm, ScheduleForm


# ============================================
# HELPER: Standard JSON response
# AUTHOR: Afroza Hoque Rimu - Consistent API responses
# ============================================
def api_response(success=True, data=None, message='', status=200):
    """Standardized JSON response format for all APIs."""
    return JsonResponse({
        'success': success,
        'message': message,
        'data': data or {},
    }, status=status)


# ============================================
# HOME / SPA ENTRY POINT
# AUTHOR: Maksura Jahan Likhon
# Renders the main single-page application
# ============================================
def home(request):
    """Main entry — serves the SPA which handles routing client-side."""
    context = {
        'user': request.user if request.user.is_authenticated else None,
        'is_authenticated': request.user.is_authenticated,
        'role': request.user.role if request.user.is_authenticated else None,
    }
    return render(request, 'index.html', context)


# ============================================
# AUTHENTICATION VIEWS
# AUTHOR: Maksura Jahan Likhon
# CONTRIBUTOR: Afroza Hoque Rimu - Error handling
# ============================================
@require_POST
@csrf_exempt
def api_login(request):
    """API endpoint for user login."""
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return api_response(False, message='Invalid JSON', status=400)

    university_id = data.get('university_id', '').strip().upper()
    password = data.get('password', '')

    if not university_id or not password:
        return api_response(False, message='ID and password required', status=400)

    # Lookup by university_id, then auth via username (they're the same)
    try:
        user_obj = User.objects.get(university_id=university_id)
    except User.DoesNotExist:
        return api_response(False, message='Invalid credentials', status=401)

    user = authenticate(request, username=user_obj.username, password=password)
    if user is None:
        return api_response(False, message='Invalid credentials', status=401)

    login(request, user)
    return api_response(True, message='Login successful', data={
        'university_id': user.university_id,
        'role': user.role,
        'full_name': user.full_name,
    })


@require_POST
@csrf_exempt
def api_register(request):
    """API endpoint for new user registration."""
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return api_response(False, message='Invalid JSON', status=400)

    # Sanitize inputs (Rimu's contribution)
    uid = data.get('university_id', '').strip().upper()
    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip().lower()
    phone = data.get('phone', '').strip()
    role = data.get('role', 'student')
    password = data.get('password', '')
    password_confirm = data.get('password_confirm', '')

    # ---- Validation (Rimu) ----
    if not all([uid, full_name, email, password]):
        return api_response(False, message='All required fields must be filled', status=400)
    if len(uid) < 6:
        return api_response(False, message='ID must be at least 6 characters', status=400)
    if len(password) < 6:
        return api_response(False, message='Password must be at least 6 characters', status=400)
    if password != password_confirm:
        return api_response(False, message='Passwords do not match', status=400)
    if role not in ('student', 'admin'):
        return api_response(False, message='Invalid role', status=400)
    if User.objects.filter(university_id=uid).exists():
        return api_response(False, message='This ID is already registered', status=409)
    if User.objects.filter(email=email).exists():
        return api_response(False, message='This email is already in use', status=409)

    # ---- Create user ----
    user = User.objects.create_user(
        username=uid,
        password=password,
        email=email,
        university_id=uid,
        full_name=full_name,
        phone=phone,
        role=role,
    )
    login(request, user)
    return api_response(True, message='Registration successful', data={
        'university_id': user.university_id,
        'role': user.role,
        'full_name': user.full_name,
    })


@require_POST
@csrf_exempt
def api_logout(request):
    """API endpoint for logout."""
    logout(request)
    return api_response(True, message='Logged out successfully')


@require_GET
def api_session(request):
    """Check current session status."""
    if request.user.is_authenticated:
        return api_response(True, data={
            'authenticated': True,
            'university_id': request.user.university_id,
            'role': request.user.role,
            'full_name': request.user.full_name,
        })
    return api_response(True, data={'authenticated': False})


# ============================================
# BUS & ROUTE API ENDPOINTS
# AUTHOR: Ashik Roy - Database queries
# CONTRIBUTOR: Maksura Jahan Likhon - Endpoint structure
# ============================================
@require_GET
def api_buses(request):
    """Returns all buses with their current location and route stops."""
    buses = Bus.objects.prefetch_related('stops').all()
    data = []
    for bus in buses:
        data.append({
            'id': bus.id,
            'name': bus.name,
            'route_description': bus.route_description,
            'status': bus.status,
            'color': bus.color_hex,
            'current_lat': bus.current_lat,
            'current_lng': bus.current_lng,
            'last_updated': bus.last_updated.isoformat() if bus.last_updated else None,
            'stops': [
                {
                    'name': s.stop_name,
                    'lat': s.latitude,
                    'lng': s.longitude,
                    'order': s.order,
                }
                for s in bus.stops.all().order_by('order')
            ],
        })
    return api_response(True, data={'buses': data})


# ============================================
# SCHEDULE API
# AUTHOR: Ashik Roy
# ============================================
@require_GET
def api_schedules(request):
    """Returns all bus schedules grouped by bus."""
    schedules = Schedule.objects.select_related('bus').all().order_by('bus__name', 'departure_time')
    grouped = {}
    for s in schedules:
        bus_name = s.bus.name
        if bus_name not in grouped:
            grouped[bus_name] = {
                'bus_name': bus_name,
                'color': s.bus.color_hex,
                'route': s.bus.route_description,
                'trips': [],
            }
        grouped[bus_name]['trips'].append({
            'id': s.id,
            'time': s.departure_time.strftime('%H:%M'),
            'direction': s.direction,
            'direction_display': s.get_direction_display(),
            'days': s.days,
        })
    return api_response(True, data={'schedules': list(grouped.values())})


@login_required
@require_http_methods(["POST", "PUT", "DELETE"])
@csrf_exempt
def api_schedule_manage(request, schedule_id=None):
    """Admin: Add, update, or delete schedules."""
    if request.user.role != 'admin':
        return api_response(False, message='Admin access required', status=403)

    if request.method == 'POST':
        # Create new schedule
        try:
            data = json.loads(request.body)
            bus = Bus.objects.get(id=data['bus_id'])
            sched = Schedule.objects.create(
                bus=bus,
                departure_time=data['departure_time'],
                direction=data['direction'],
                days=data.get('days', 'SAT,SUN,MON,TUE,WED,THU'),
            )
            return api_response(True, message='Schedule created', data={'id': sched.id})
        except (KeyError, Bus.DoesNotExist, ValueError) as e:
            return api_response(False, message=f'Invalid data: {e}', status=400)

    if request.method == 'DELETE' and schedule_id:
        try:
            Schedule.objects.get(id=schedule_id).delete()
            return api_response(True, message='Schedule deleted')
        except Schedule.DoesNotExist:
            return api_response(False, message='Schedule not found', status=404)

    return api_response(False, message='Invalid operation', status=400)


# ============================================
# NOTICE API
# AUTHOR: Ashik Roy - Read endpoints
# CONTRIBUTOR: Maksura Jahan Likhon - Admin write endpoints
# ============================================
@require_GET
def api_notices(request):
    """Returns all active notices."""
    notices = Notice.objects.filter(is_active=True).select_related('posted_by')
    data = [{
        'id': n.id,
        'title': n.title,
        'content': n.content,
        'priority': n.priority,
        'priority_display': n.get_priority_display(),
        'posted_by': n.posted_by.full_name if n.posted_by else 'Admin',
        'created_at': n.created_at.isoformat(),
        'time_ago': _time_ago(n.created_at),
    } for n in notices]
    return api_response(True, data={'notices': data})


@login_required
@require_POST
@csrf_exempt
def api_notice_create(request):
    """Admin: Create a new notice."""
    if request.user.role != 'admin':
        return api_response(False, message='Admin access required', status=403)

    try:
        data = json.loads(request.body)
        notice = Notice.objects.create(
            title=data['title'].strip(),
            content=data['content'].strip(),
            priority=data.get('priority', 'medium'),
            posted_by=request.user,
        )
        return api_response(True, message='Notice posted', data={'id': notice.id})
    except (KeyError, ValueError) as e:
        return api_response(False, message=f'Invalid data: {e}', status=400)


@login_required
@require_http_methods(["DELETE"])
@csrf_exempt
def api_notice_delete(request, notice_id):
    """Admin: Delete a notice."""
    if request.user.role != 'admin':
        return api_response(False, message='Admin access required', status=403)
    try:
        Notice.objects.get(id=notice_id).delete()
        return api_response(True, message='Notice deleted')
    except Notice.DoesNotExist:
        return api_response(False, message='Notice not found', status=404)


# ============================================
# COMPLAINT API
# AUTHOR: Maksura Jahan Likhon
# CONTRIBUTOR: Ashik Roy - Query optimization
# ============================================
@login_required
@require_POST
@csrf_exempt
def api_complaint_submit(request):
    """Student: Submit a new complaint."""
    if request.user.role != 'student':
        return api_response(False, message='Only students can submit complaints', status=403)

    try:
        data = json.loads(request.body)
        subject = data.get('subject', '').strip()
        message = data.get('message', '').strip()
        bus_id = data.get('bus_id')

        if len(subject) < 5:
            return api_response(False, message='Subject too short (min 5 chars)', status=400)
        if len(message) < 10:
            return api_response(False, message='Message too short (min 10 chars)', status=400)

        related_bus = Bus.objects.filter(id=bus_id).first() if bus_id else None

        complaint = Complaint.objects.create(
            student=request.user,
            subject=subject,
            message=message,
            related_bus=related_bus,
        )
        return api_response(True, message='Complaint submitted', data={'id': complaint.id})
    except json.JSONDecodeError:
        return api_response(False, message='Invalid JSON', status=400)


@login_required
@require_GET
def api_complaints_list(request):
    """Admin: List all complaints. Student: List only their own."""
    if request.user.role == 'admin':
        complaints = Complaint.objects.select_related('student', 'related_bus').all()
    else:
        complaints = Complaint.objects.filter(student=request.user).select_related('related_bus')

    data = [{
        'id': c.id,
        'subject': c.subject,
        'message': c.message,
        'student_id': c.student.university_id,
        'student_name': c.student.full_name or c.student.university_id,
        'related_bus': c.related_bus.name if c.related_bus else None,
        'status': c.status,
        'status_display': c.get_status_display(),
        'created_at': c.created_at.isoformat(),
        'time_ago': _time_ago(c.created_at),
    } for c in complaints]
    return api_response(True, data={'complaints': data})


@login_required
@require_POST
@csrf_exempt
def api_complaint_update_status(request, complaint_id):
    """Admin: Update complaint status."""
    if request.user.role != 'admin':
        return api_response(False, message='Admin access required', status=403)

    try:
        data = json.loads(request.body)
        new_status = data.get('status')
        if new_status not in ('pending', 'reviewing', 'resolved', 'dismissed'):
            return api_response(False, message='Invalid status', status=400)
        complaint = Complaint.objects.get(id=complaint_id)
        complaint.status = new_status
        complaint.save()
        return api_response(True, message='Status updated')
    except Complaint.DoesNotExist:
        return api_response(False, message='Complaint not found', status=404)


# ============================================
# GPS / REAL-TIME ENDPOINTS
# AUTHOR: Grace Pranto Bairagee (ID: 20234103237)
# Real-time & Maps Specialist
# ============================================
@require_POST
@csrf_exempt
def api_gps_update(request):
    """Receives GPS coordinates from a paired phone (admin sender)."""
    try:
        data = json.loads(request.body)
        bus_id = data.get('bus_id')
        lat = float(data.get('latitude'))
        lng = float(data.get('longitude'))
        accuracy = data.get('accuracy')
        speed = data.get('speed')

        bus = Bus.objects.get(id=bus_id)
        bus.current_lat = lat
        bus.current_lng = lng
        bus.last_updated = timezone.now()
        bus.save()

        # Optional: Log GPS history
        GPSLog.objects.create(
            bus=bus,
            latitude=lat,
            longitude=lng,
            accuracy=accuracy,
            speed=speed,
        )
        return api_response(True, message='GPS updated', data={
            'bus': bus.name,
            'lat': lat,
            'lng': lng,
        })
    except (KeyError, ValueError, TypeError) as e:
        return api_response(False, message=f'Invalid GPS data: {e}', status=400)
    except Bus.DoesNotExist:
        return api_response(False, message='Bus not found', status=404)


@require_GET
def api_gps_live(request):
    """Returns live coordinates for all buses (polled by frontend)."""
    buses = Bus.objects.all()
    data = [{
        'id': b.id,
        'name': b.name,
        'lat': b.current_lat,
        'lng': b.current_lng,
        'color': b.color_hex,
        'status': b.status,
        'last_updated': b.last_updated.isoformat() if b.last_updated else None,
    } for b in buses]
    return api_response(True, data={'buses': data})


def gps_sender_page(request):
    """Page that admin opens on a phone to broadcast its GPS location."""
    buses = Bus.objects.all()
    return render(request, 'gps_sender.html', {'buses': buses})


# ============================================
# CREDITS / TEAM INFO
# AUTHOR: Maksura Jahan Likhon
# ============================================
@require_GET
def api_credits(request):
    """Returns team member info for the credits modal."""
    team = [
        {'id': '20234103211', 'name': 'Nahid Hassan',
         'role': 'Frontend Developer (UI/UX)'},
        {'id': '20234103237', 'name': 'Grace Pranto Bairagee',
         'role': 'Real-time & Maps Specialist'},
        {'id': '20234103239', 'name': 'Afroza Hoque Rimu',
         'role': 'QA & System Integrator'},
        {'id': '20324103254', 'name': 'Maksura Jahan Likhon',
         'role': 'Team Lead & Backend Architect'},
        {'id': '20234103268', 'name': 'Ashik Roy',
         'role': 'Feature Developer (Database)'},
    ]
    return api_response(True, data={'team': team})


# ============================================
# UTILITY: Time ago formatter
# AUTHOR: Afroza Hoque Rimu - UX helper
# ============================================
def _time_ago(dt):
    """Convert datetime to human-readable 'X minutes ago'."""
    diff = timezone.now() - dt
    seconds = diff.total_seconds()
    if seconds < 60:
        return f'{int(seconds)}s ago'
    if seconds < 3600:
        return f'{int(seconds // 60)}m ago'
    if seconds < 86400:
        return f'{int(seconds // 3600)}h ago'
    return f'{int(seconds // 86400)}d ago'
    
# ============================================
# ADMIN: GPS RESET ENDPOINT
# AUTHOR: Grace Pranto Bairagee - Map management
# ============================================
@login_required
@require_POST
@csrf_exempt
def api_gps_reset(request):
    """Admin: Reset all bus locations to their first stop."""
    if request.user.role != 'admin':
        return api_response(False, message='Admin access required', status=403)
    
    count = 0
    for bus in Bus.objects.all():
        first_stop = bus.stops.order_by('order').first()
        if first_stop:
            bus.current_lat = first_stop.latitude
            bus.current_lng = first_stop.longitude
            bus.last_updated = timezone.now()
            bus.save()
            count += 1
    
    return api_response(True, message=f'Reset {count} buses to starting positions',
                        data={'count': count})



# ============================================
# DRIVER AUTHENTICATION ENDPOINT
# AUTHOR: Grace Pranto Bairagee - Driver login
# Validates driver password for GPS access
# ============================================
from django.conf import settings

@require_POST
@csrf_exempt
def api_driver_auth(request):
    """Verify driver password before allowing GPS broadcast."""
    try:
        data = json.loads(request.body)
        password = data.get('password', '')
        if password == settings.DRIVER_PASSWORD:
            return api_response(True, message='Driver authenticated')
        return api_response(False, message='Invalid driver password', status=401)
    except json.JSONDecodeError:
        return api_response(False, message='Invalid request', status=400)
