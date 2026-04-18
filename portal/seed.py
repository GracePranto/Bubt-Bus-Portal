"""
============================================
FILE: portal/seed.py
PURPOSE: Populate database with initial data (buses, routes, schedules, notices, users)
AUTHOR: Ashik Roy (ID: 20234103268) - Database Specialist
CONTRIBUTORS:
  - Grace Pranto Bairagee (ID: 20234103237) - Real Dhaka GPS coordinates research
  - Maksura Jahan Likhon (ID: 20324103254) - Admin account setup
  - Afroza Hoque Rimu (ID: 20234103239) - Test data variety
============================================

USAGE:
    python manage.py shell
    >>> exec(open('portal/seed.py').read())
"""
import os
import django
import random
from datetime import time, timedelta
from django.utils import timezone

# Setup Django (only needed if run standalone)
try:
    from portal.models import User, Bus, RouteStop, Schedule, Notice, Complaint
except ImportError:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bubt_portal.settings')
    django.setup()
    from portal.models import User, Bus, RouteStop, Schedule, Notice, Complaint


print("\n" + "="*60)
print("  BUBT BUS PORTAL - DATABASE SEEDING")
print("="*60 + "\n")


# ============================================
# CLEAR EXISTING DATA (fresh start)
# AUTHOR: Ashik Roy
# ============================================
print("🗑️  Clearing existing data...")
Complaint.objects.all().delete()
Notice.objects.all().delete()
Schedule.objects.all().delete()
RouteStop.objects.all().delete()
Bus.objects.all().delete()
User.objects.filter(is_superuser=False).delete()


# ============================================
# CREATE ADMIN ACCOUNT
# AUTHOR: Maksura Jahan Likhon
# ============================================
print("👤 Creating admin account...")
if not User.objects.filter(username='ADMIN001').exists():
    admin_user = User.objects.create_user(
        username='ADMIN001',
        password='admin123',
        email='admin@bubt.edu.bd',
        university_id='ADMIN001',
        role='admin',
        full_name='Transport Administrator',
        is_staff=True,
    )
    print(f"   ✅ Admin created: ADMIN001 / admin123")
else:
    admin_user = User.objects.get(username='ADMIN001')
    print(f"   ℹ️  Admin already exists")


# ============================================
# CREATE SAMPLE STUDENT ACCOUNT
# AUTHOR: Maksura Jahan Likhon
# ============================================
print("👨‍🎓 Creating sample student account...")
if not User.objects.filter(username='STU2024001').exists():
    student_user = User.objects.create_user(
        username='STU2024001',
        password='student123',
        email='student@bubt.edu.bd',
        university_id='STU2024001',
        role='student',
        full_name='Sample Student',
    )
    print(f"   ✅ Student created: STU2024001 / student123")
else:
    student_user = User.objects.get(username='STU2024001')


# ============================================
# CREATE BUSES WITH REAL DHAKA COORDINATES
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Grace Pranto Bairagee - Coordinate research from OpenStreetMap
# ============================================
print("\n🚌 Creating buses and routes...")

# BUBT campus coordinates (final stop for all routes)
BUBT_COORDS = (23.8223, 90.3654)

BUSES_DATA = [
    {
        'name': 'Buriganga',
        'color': '#EF4444',  # Red
        'description': 'Asad Gate → Shyamoli → Mirpur 1 → BUBT',
        'stops': [
            ('Asad Gate', 23.7615, 90.3697),
            ('Shyamoli', 23.7728, 90.3651),
            ('Mirpur 1', 23.7956, 90.3537),
            ('BUBT Campus', BUBT_COORDS[0], BUBT_COORDS[1]),
        ]
    },
    {
        'name': 'Brahmaputra',
        'color': '#10B981',  # Green
        'description': 'Hemayetpur → Amin Bazar → Gabtoli → Majar Road → Mirpur 1 → BUBT',
        'stops': [
            ('Hemayetpur', 23.7886, 90.2569),
            ('Amin Bazar', 23.7833, 90.3167),
            ('Gabtoli', 23.7800, 90.3450),
            ('Majar Road', 23.7910, 90.3490),
            ('Mirpur 1', 23.7956, 90.3537),
            ('BUBT Campus', BUBT_COORDS[0], BUBT_COORDS[1]),
        ]
    },
    {
        'name': 'Padma',
        'color': '#F59E0B',  # Amber
        'description': 'Shyamoli → Agargaon → Kazipara → Mirpur 10 → BUBT',
        'stops': [
            ('Shyamoli', 23.7728, 90.3651),
            ('Agargaon', 23.7780, 90.3795),
            ('Kazipara', 23.7960, 90.3760),
            ('Mirpur 10', 23.8069, 90.3687),
            ('BUBT Campus', BUBT_COORDS[0], BUBT_COORDS[1]),
        ]
    },
    {
        'name': 'Meghna',
        'color': '#8B5CF6',  # Purple
        'description': 'Mirpur 14 → Mirpur 10 → Mirpur 11 → BUBT',
        'stops': [
            ('Mirpur 14', 23.8245, 90.3790),
            ('Mirpur 10', 23.8069, 90.3687),
            ('Mirpur 11', 23.8190, 90.3650),
            ('BUBT Campus', BUBT_COORDS[0], BUBT_COORDS[1]),
        ]
    },
    {
        'name': 'Jamuna',
        'color': '#EC4899',  # Pink
        'description': 'ECB → Kalsi Bridge → Mirpur 12 → BUBT',
        'stops': [
            ('ECB Chottor', 23.8330, 90.3920),
            ('Kalsi Bridge', 23.8380, 90.3810),
            ('Mirpur 12', 23.8290, 90.3660),
            ('BUBT Campus', BUBT_COORDS[0], BUBT_COORDS[1]),
        ]
    },
]

created_buses = []
for bus_data in BUSES_DATA:
    bus = Bus.objects.create(
        name=bus_data['name'],
        route_description=bus_data['description'],
        color_hex=bus_data['color'],
        status='active',
        # Set initial position to first stop
        current_lat=bus_data['stops'][0][1],
        current_lng=bus_data['stops'][0][2],
        last_updated=timezone.now(),
    )
    created_buses.append(bus)
    
    # Create stops
    for order, (name, lat, lng) in enumerate(bus_data['stops']):
        RouteStop.objects.create(
            bus=bus,
            stop_name=name,
            latitude=lat,
            longitude=lng,
            order=order,
        )
    print(f"   ✅ {bus.name} created with {len(bus_data['stops'])} stops")


# ============================================
# CREATE RANDOM SCHEDULES
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - Time variety
# ============================================
print("\n📅 Creating schedules...")

# Morning departures (to campus) and evening (from campus)
TO_CAMPUS_TIMES = [time(7, 0), time(7, 30), time(8, 0), time(8, 30), time(9, 0)]
FROM_CAMPUS_TIMES = [time(15, 30), time(16, 0), time(16, 30), time(17, 0), time(17, 30)]

schedule_count = 0
for bus in created_buses:
    # Add 2-3 morning trips per bus
    for t in random.sample(TO_CAMPUS_TIMES, k=random.randint(2, 3)):
        Schedule.objects.create(
            bus=bus,
            departure_time=t,
            direction='to_campus',
        )
        schedule_count += 1
    
    # Add 2-3 evening trips per bus
    for t in random.sample(FROM_CAMPUS_TIMES, k=random.randint(2, 3)):
        Schedule.objects.create(
            bus=bus,
            departure_time=t,
            direction='from_campus',
        )
        schedule_count += 1

print(f"   ✅ {schedule_count} schedule entries created")


# ============================================
# CREATE RANDOM NOTICES
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - Notice variety for QA
# ============================================
print("\n📢 Creating notices...")

NOTICES = [
    {
        'title': '🎉 Welcome to BUBT Bus Portal!',
        'content': 'We are excited to launch our new real-time bus tracking system. Now you can track all 5 buses live, view schedules, and stay updated with notices.',
        'priority': 'high',
    },
    {
        'title': 'Buriganga Bus - Schedule Change',
        'content': 'Starting next week, the Buriganga bus morning trip from Asad Gate will depart 15 minutes earlier at 6:45 AM due to traffic concerns.',
        'priority': 'medium',
    },
    {
        'title': '⚠️ Padma Bus - Temporary Route Change',
        'content': 'Due to road construction near Agargaon, the Padma bus will take an alternate route via Taltola for the next 3 days.',
        'priority': 'urgent',
    },
    {
        'title': 'Holiday Notice - Friday Service',
        'content': 'Please note that bus service is not available on Fridays as the university remains closed.',
        'priority': 'low',
    },
    {
        'title': 'New Bus Stop Added: Kazipara',
        'content': 'A new bus stop has been added at Kazipara for the Padma route. Students can now board/alight at this convenient location.',
        'priority': 'medium',
    },
    {
        'title': '🛠️ Maintenance Schedule - Meghna Bus',
        'content': 'The Meghna bus will undergo routine maintenance this Saturday. Please use alternative buses (Brahmaputra or Jamuna) for your commute.',
        'priority': 'high',
    },
    {
        'title': 'Student Feedback Survey',
        'content': 'Please take a moment to fill out our transport feedback form available in the complaint section. Your input helps us improve!',
        'priority': 'low',
    },
]

for notice_data in NOTICES:
    Notice.objects.create(
        title=notice_data['title'],
        content=notice_data['content'],
        priority=notice_data['priority'],
        posted_by=admin_user,
    )
    print(f"   ✅ Notice: {notice_data['title'][:50]}...")


# ============================================
# CREATE RANDOM COMPLAINTS
# AUTHOR: Ashik Roy
# CONTRIBUTOR: Afroza Hoque Rimu - Edge case complaints for testing
# ============================================
print("\n📝 Creating sample complaints...")

COMPLAINTS = [
    {
        'subject': 'Bus arrived late on Sunday',
        'message': 'The Buriganga bus arrived 25 minutes late yesterday. We had to wait at Shyamoli stop in the rain. Please investigate.',
        'bus_name': 'Buriganga',
        'status': 'pending',
    },
    {
        'subject': 'AC not working in Padma bus',
        'message': 'The air conditioning in the Padma bus has not been working for the past week. Students are very uncomfortable, especially during peak heat.',
        'bus_name': 'Padma',
        'status': 'reviewing',
    },
    {
        'subject': 'Driver was very helpful',
        'message': 'I want to commend the Brahmaputra bus driver for being patient and helpful when I lost my ID card on the bus. Great service!',
        'bus_name': 'Brahmaputra',
        'status': 'resolved',
    },
    {
        'subject': 'Need an extra trip in evening',
        'message': 'The Meghna bus only has one evening trip. Many students stay back for lab classes and miss the bus. Please add another evening service.',
        'bus_name': 'Meghna',
        'status': 'pending',
    },
    {
        'subject': 'Bus skipped my stop',
        'message': 'The Jamuna bus skipped the Kalsi Bridge stop yesterday morning without any prior notice. I had to take a rickshaw to BUBT.',
        'bus_name': 'Jamuna',
        'status': 'reviewing',
    },
    {
        'subject': 'Live tracking is amazing!',
        'message': 'The new live tracking feature is fantastic. I no longer have to guess when the bus will arrive. Thank you for this initiative!',
        'bus_name': None,
        'status': 'resolved',
    },
]

for c in COMPLAINTS:
    bus_obj = None
    if c['bus_name']:
        bus_obj = Bus.objects.filter(name=c['bus_name']).first()
    
    Complaint.objects.create(
        student=student_user,
        subject=c['subject'],
        message=c['message'],
        related_bus=bus_obj,
        status=c['status'],
    )
    print(f"   ✅ Complaint: {c['subject'][:40]}...")


# ============================================
# FINAL SUMMARY
# ============================================
print("\n" + "="*60)
print("  ✅ SEEDING COMPLETE!")
print("="*60)
print(f"  Users:       {User.objects.count()}")
print(f"  Buses:       {Bus.objects.count()}")
print(f"  Route Stops: {RouteStop.objects.count()}")
print(f"  Schedules:   {Schedule.objects.count()}")
print(f"  Notices:     {Notice.objects.count()}")
print(f"  Complaints:  {Complaint.objects.count()}")
print("="*60)
print("\n🔑 LOGIN CREDENTIALS:")
print("   Admin:   ADMIN001    / admin123")
print("   Student: STU2024001  / student123")
print("="*60 + "\n")
