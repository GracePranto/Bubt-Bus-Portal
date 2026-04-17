"""
============================================
FILE: portal/management/commands/seed.py
PURPOSE: Django management command to populate database
AUTHOR: Ashik Roy (ID: 20234103268) - Database Specialist
CONTRIBUTORS:
  - Grace Pranto Bairagee (ID: 20234103237) - Real Dhaka GPS coordinates
  - Maksura Jahan Likhon (ID: 20324103254) - Admin account setup
  - Afroza Hoque Rimu (ID: 20234103239) - Test data variety
============================================

USAGE: python manage.py seed
"""
import random
from datetime import time
from django.core.management.base import BaseCommand
from django.utils import timezone
from portal.models import User, Bus, RouteStop, Schedule, Notice, Complaint


class Command(BaseCommand):
    help = 'Seeds the database with initial buses, routes, schedules, notices, and users'

    def handle(self, *args, **options):
        self.stdout.write("\n" + "="*60)
        self.stdout.write("  BUBT BUS PORTAL - DATABASE SEEDING")
        self.stdout.write("="*60 + "\n")

        # ============================================
        # CLEAR EXISTING DATA
        # AUTHOR: Ashik Roy
        # ============================================
        self.stdout.write("[*] Clearing existing data...")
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
        self.stdout.write("[*] Creating admin account...")
        admin_user, created = User.objects.get_or_create(
            username='ADMIN001',
            defaults={
                'email': 'admin@bubt.edu.bd',
                'university_id': 'ADMIN001',
                'role': 'admin',
                'full_name': 'Transport Administrator',
                'is_staff': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("   [OK] Admin: ADMIN001 / admin123"))
        else:
            self.stdout.write("   [INFO] Admin already exists")

        # ============================================
        # CREATE SAMPLE STUDENT ACCOUNT
        # AUTHOR: Maksura Jahan Likhon
        # ============================================
        self.stdout.write("[*] Creating sample student account...")
        student_user, created = User.objects.get_or_create(
            username='STU2024001',
            defaults={
                'email': 'student@bubt.edu.bd',
                'university_id': 'STU2024001',
                'role': 'student',
                'full_name': 'Sample Student',
            }
        )
        if created:
            student_user.set_password('student123')
            student_user.save()
            self.stdout.write(self.style.SUCCESS("   [OK] Student: STU2024001 / student123"))

        # ============================================
        # CREATE BUSES WITH REAL DHAKA COORDINATES
        # AUTHOR: Ashik Roy
        # CONTRIBUTOR: Grace Pranto Bairagee - OpenStreetMap research
        # ============================================
        self.stdout.write("\n[*] Creating buses and routes...")

        BUBT_COORDS = (23.8223, 90.3654)

        BUSES_DATA = [
            {
                'name': 'Buriganga',
                'color': '#EF4444',
                'description': 'Asad Gate -> Shyamoli -> Mirpur 1 -> BUBT',
                'stops': [
                    ('Asad Gate', 23.7615, 90.3697),
                    ('Shyamoli', 23.7728, 90.3651),
                    ('Mirpur 1', 23.7956, 90.3537),
                    ('BUBT Campus', BUBT_COORDS[0], BUBT_COORDS[1]),
                ]
            },
            {
                'name': 'Brahmaputra',
                'color': '#10B981',
                'description': 'Hemayetpur -> Amin Bazar -> Gabtoli -> Majar Road -> Mirpur 1 -> BUBT',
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
                'color': '#F59E0B',
                'description': 'Shyamoli -> Agargaon -> Kazipara -> Mirpur 10 -> BUBT',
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
                'color': '#8B5CF6',
                'description': 'Mirpur 14 -> Mirpur 10 -> Mirpur 11 -> BUBT',
                'stops': [
                    ('Mirpur 14', 23.8245, 90.3790),
                    ('Mirpur 10', 23.8069, 90.3687),
                    ('Mirpur 11', 23.8190, 90.3650),
                    ('BUBT Campus', BUBT_COORDS[0], BUBT_COORDS[1]),
                ]
            },
            {
                'name': 'Jamuna',
                'color': '#EC4899',
                'description': 'ECB -> Kalsi Bridge -> Mirpur 12 -> BUBT',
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
                current_lat=bus_data['stops'][0][1],
                current_lng=bus_data['stops'][0][2],
                last_updated=timezone.now(),
            )
            created_buses.append(bus)

            for order, (name, lat, lng) in enumerate(bus_data['stops']):
                RouteStop.objects.create(
                    bus=bus, stop_name=name,
                    latitude=lat, longitude=lng, order=order,
                )
            self.stdout.write(self.style.SUCCESS(
                f"   [OK] {bus.name} created with {len(bus_data['stops'])} stops"
            ))

        # ============================================
        # CREATE RANDOM SCHEDULES
        # AUTHOR: Ashik Roy
        # CONTRIBUTOR: Afroza Hoque Rimu - Time variety
        # ============================================
        self.stdout.write("\n[*] Creating schedules...")
        TO_CAMPUS_TIMES = [time(7, 0), time(7, 30), time(8, 0), time(8, 30), time(9, 0)]
        FROM_CAMPUS_TIMES = [time(15, 30), time(16, 0), time(16, 30), time(17, 0), time(17, 30)]

        schedule_count = 0
        for bus in created_buses:
            for t in random.sample(TO_CAMPUS_TIMES, k=random.randint(2, 3)):
                Schedule.objects.create(bus=bus, departure_time=t, direction='to_campus')
                schedule_count += 1
            for t in random.sample(FROM_CAMPUS_TIMES, k=random.randint(2, 3)):
                Schedule.objects.create(bus=bus, departure_time=t, direction='from_campus')
                schedule_count += 1
        self.stdout.write(self.style.SUCCESS(f"   [OK] {schedule_count} schedule entries"))

        # ============================================
        # CREATE NOTICES
        # AUTHOR: Ashik Roy
        # CONTRIBUTOR: Afroza Hoque Rimu - Notice variety
        # ============================================
        self.stdout.write("\n[*] Creating notices...")
        NOTICES = [
            {'title': 'Welcome to BUBT Bus Portal!',
             'content': 'We are excited to launch our new real-time bus tracking system. Now you can track all 5 buses live, view schedules, and stay updated with notices.',
             'priority': 'high'},
            {'title': 'Buriganga Bus - Schedule Change',
             'content': 'Starting next week, the Buriganga bus morning trip from Asad Gate will depart 15 minutes earlier at 6:45 AM due to traffic concerns.',
             'priority': 'medium'},
            {'title': 'Padma Bus - Temporary Route Change',
             'content': 'Due to road construction near Agargaon, the Padma bus will take an alternate route via Taltola for the next 3 days.',
             'priority': 'urgent'},
            {'title': 'Holiday Notice - Friday Service',
             'content': 'Please note that bus service is not available on Fridays as the university remains closed.',
             'priority': 'low'},
            {'title': 'New Bus Stop Added: Kazipara',
             'content': 'A new bus stop has been added at Kazipara for the Padma route. Students can now board/alight at this convenient location.',
             'priority': 'medium'},
            {'title': 'Maintenance Schedule - Meghna Bus',
             'content': 'The Meghna bus will undergo routine maintenance this Saturday. Please use alternative buses (Brahmaputra or Jamuna) for your commute.',
             'priority': 'high'},
            {'title': 'Student Feedback Survey',
             'content': 'Please take a moment to fill out our transport feedback form available in the complaint section. Your input helps us improve!',
             'priority': 'low'},
        ]
        for n in NOTICES:
            Notice.objects.create(
                title=n['title'], content=n['content'],
                priority=n['priority'], posted_by=admin_user,
            )
            self.stdout.write(f"   [OK] {n['title'][:50]}")

        # ============================================
        # CREATE COMPLAINTS
        # AUTHOR: Ashik Roy
        # CONTRIBUTOR: Afroza Hoque Rimu - Edge cases
        # ============================================
        self.stdout.write("\n[*] Creating sample complaints...")
        COMPLAINTS = [
            {'subject': 'Bus arrived late on Sunday',
             'message': 'The Buriganga bus arrived 25 minutes late yesterday. We had to wait at Shyamoli stop in the rain. Please investigate.',
             'bus_name': 'Buriganga', 'status': 'pending'},
            {'subject': 'AC not working in Padma bus',
             'message': 'The air conditioning in the Padma bus has not been working for the past week. Students are very uncomfortable, especially during peak heat.',
             'bus_name': 'Padma', 'status': 'reviewing'},
            {'subject': 'Driver was very helpful',
             'message': 'I want to commend the Brahmaputra bus driver for being patient and helpful when I lost my ID card on the bus. Great service!',
             'bus_name': 'Brahmaputra', 'status': 'resolved'},
            {'subject': 'Need an extra trip in evening',
             'message': 'The Meghna bus only has one evening trip. Many students stay back for lab classes and miss the bus. Please add another evening service.',
             'bus_name': 'Meghna', 'status': 'pending'},
            {'subject': 'Bus skipped my stop',
             'message': 'The Jamuna bus skipped the Kalsi Bridge stop yesterday morning without any prior notice. I had to take a rickshaw to BUBT.',
             'bus_name': 'Jamuna', 'status': 'reviewing'},
            {'subject': 'Live tracking is amazing!',
             'message': 'The new live tracking feature is fantastic. I no longer have to guess when the bus will arrive. Thank you for this initiative!',
             'bus_name': None, 'status': 'resolved'},
        ]
        for c in COMPLAINTS:
            bus_obj = Bus.objects.filter(name=c['bus_name']).first() if c['bus_name'] else None
            Complaint.objects.create(
                student=student_user, subject=c['subject'],
                message=c['message'], related_bus=bus_obj, status=c['status'],
            )
            self.stdout.write(f"   [OK] {c['subject'][:40]}")

        # ============================================
        # FINAL SUMMARY
        # ============================================
        self.stdout.write("\n" + "="*60)
        self.stdout.write(self.style.SUCCESS("  SEEDING COMPLETE!"))
        self.stdout.write("="*60)
        self.stdout.write(f"  Users:       {User.objects.count()}")
        self.stdout.write(f"  Buses:       {Bus.objects.count()}")
        self.stdout.write(f"  Route Stops: {RouteStop.objects.count()}")
        self.stdout.write(f"  Schedules:   {Schedule.objects.count()}")
        self.stdout.write(f"  Notices:     {Notice.objects.count()}")
        self.stdout.write(f"  Complaints:  {Complaint.objects.count()}")
        self.stdout.write("="*60)
        self.stdout.write("\nLOGIN CREDENTIALS:")
        self.stdout.write("   Admin:   ADMIN001    / admin123")
        self.stdout.write("   Student: STU2024001  / student123")
        self.stdout.write("="*60 + "\n")
