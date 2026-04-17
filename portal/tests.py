"""
============================================
FILE: portal/tests.py
PURPOSE: Unit and integration tests for the BUBT Bus Portal
AUTHOR: Afroza Hoque Rimu (ID: 20234103239) - QA & System Integrator
============================================
"""
from django.test import TestCase, Client
from django.urls import reverse
from portal.models import User, Bus, RouteStop, Schedule, Notice, Complaint


# ============================================
# SMOKE TESTS - Phase 1
# AUTHOR: Afroza Hoque Rimu
# ============================================
class HomePageTest(TestCase):
    """Verifies the server responds correctly."""
    
    def setUp(self):
        self.client = Client()
    
    def test_home_page_loads(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_home_page_contains_title(self):
        response = self.client.get('/')
        self.assertContains(response, 'BUBT Bus Portal')


# ============================================
# USER MODEL TESTS - Phase 2
# AUTHOR: Afroza Hoque Rimu
# ============================================
class UserModelTest(TestCase):
    """Tests for the custom User model with roles."""
    
    def test_create_student_user(self):
        user = User.objects.create_user(
            username='STU001',
            password='testpass123',
            university_id='STU001',
            role='student',
            email='stu@test.com',
        )
        self.assertEqual(user.role, 'student')
        self.assertEqual(user.university_id, 'STU001')
    
    def test_create_admin_user(self):
        user = User.objects.create_user(
            username='ADM001',
            password='testpass123',
            university_id='ADM001',
            role='admin',
            email='adm@test.com',
        )
        self.assertEqual(user.role, 'admin')
    
    def test_university_id_unique(self):
        User.objects.create_user(
            username='UNIQUE1', password='x', university_id='UNIQUE1',
            role='student', email='a@a.com'
        )
        with self.assertRaises(Exception):
            User.objects.create_user(
                username='UNIQUE2', password='x', university_id='UNIQUE1',
                role='student', email='b@b.com'
            )


# ============================================
# BUS MODEL TESTS - Phase 2
# AUTHOR: Afroza Hoque Rimu
# ============================================
class BusModelTest(TestCase):
    """Tests for the Bus model and its relationships."""
    
    def setUp(self):
        self.bus = Bus.objects.create(
            name='TestBus',
            route_description='Test Route',
            color_hex='#FF0000',
        )
    
    def test_bus_creation(self):
        self.assertEqual(self.bus.name, 'TestBus')
        self.assertEqual(self.bus.status, 'active')
    
    def test_bus_string_representation(self):
        self.assertEqual(str(self.bus), 'TestBus')
    
    def test_route_stops_relationship(self):
        RouteStop.objects.create(
            bus=self.bus, stop_name='Stop1',
            latitude=23.8, longitude=90.3, order=0
        )
        RouteStop.objects.create(
            bus=self.bus, stop_name='Stop2',
            latitude=23.81, longitude=90.31, order=1
        )
        self.assertEqual(self.bus.stops.count(), 2)


# ============================================
# NOTICE & COMPLAINT TESTS - Phase 2
# AUTHOR: Afroza Hoque Rimu
# ============================================
class NoticeComplaintTest(TestCase):
    """Tests for Notice and Complaint models."""
    
    def setUp(self):
        self.admin = User.objects.create_user(
            username='ADM', password='x', university_id='ADM',
            role='admin', email='a@a.com'
        )
        self.student = User.objects.create_user(
            username='STU', password='x', university_id='STU',
            role='student', email='s@s.com'
        )
    
    def test_notice_creation(self):
        notice = Notice.objects.create(
            title='Test Notice',
            content='This is a test notice content.',
            priority='high',
            posted_by=self.admin,
        )
        self.assertTrue(notice.is_active)
        self.assertEqual(notice.priority, 'high')
    
    def test_complaint_creation(self):
        complaint = Complaint.objects.create(
            student=self.student,
            subject='Test Issue',
            message='This is a test complaint message.',
        )
        self.assertEqual(complaint.status, 'pending')
        self.assertEqual(complaint.student.role, 'student')
        

# ============================================
# AUTHENTICATION API TESTS - Phase 3
# AUTHOR: Afroza Hoque Rimu
# ============================================
import json

class AuthAPITest(TestCase):
    """Tests for login, register, and session APIs."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='TESTAUTH001', password='testpass123',
            university_id='TESTAUTH001', role='student',
            email='auth@test.com', full_name='Test User',
        )
    
    def test_login_success(self):
        response = self.client.post('/api/auth/login/',
            json.dumps({'university_id': 'TESTAUTH001', 'password': 'testpass123'}),
            content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['role'], 'student')
    
    def test_login_wrong_password(self):
        response = self.client.post('/api/auth/login/',
            json.dumps({'university_id': 'TESTAUTH001', 'password': 'wrong'}),
            content_type='application/json')
        self.assertEqual(response.status_code, 401)
    
    def test_login_missing_fields(self):
        response = self.client.post('/api/auth/login/',
            json.dumps({'university_id': 'TESTAUTH001'}),
            content_type='application/json')
        self.assertEqual(response.status_code, 400)
    
    def test_register_success(self):
        response = self.client.post('/api/auth/register/',
            json.dumps({
                'university_id': 'NEWUSER001', 'password': 'newpass123',
                'password_confirm': 'newpass123', 'email': 'new@test.com',
                'full_name': 'New User', 'role': 'student',
            }),
            content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(university_id='NEWUSER001').exists())
    
    def test_register_password_mismatch(self):
        response = self.client.post('/api/auth/register/',
            json.dumps({
                'university_id': 'NEWUSER002', 'password': 'pass1234',
                'password_confirm': 'different', 'email': 'x@test.com',
                'full_name': 'X', 'role': 'student',
            }),
            content_type='application/json')
        self.assertEqual(response.status_code, 400)
    
    def test_session_unauthenticated(self):
        response = self.client.get('/api/auth/session/')
        self.assertFalse(response.json()['data']['authenticated'])


# ============================================
# DATA API TESTS - Phase 3
# AUTHOR: Afroza Hoque Rimu
# ============================================
class DataAPITest(TestCase):
    """Tests for buses, schedules, notices APIs."""
    
    def setUp(self):
        self.client = Client()
        self.bus = Bus.objects.create(
            name='APITestBus', route_description='Test',
            color_hex='#000000',
        )
    
    def test_buses_endpoint(self):
        response = self.client.get('/api/buses/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('buses', data['data'])
    
    def test_schedules_endpoint(self):
        response = self.client.get('/api/schedules/')
        self.assertEqual(response.status_code, 200)
    
    def test_notices_endpoint(self):
        response = self.client.get('/api/notices/')
        self.assertEqual(response.status_code, 200)
    
    def test_credits_endpoint(self):
        response = self.client.get('/api/credits/')
        self.assertEqual(response.status_code, 200)
        team = response.json()['data']['team']
        self.assertEqual(len(team), 5)


# ============================================
# GPS API TESTS - Phase 3
# AUTHOR: Afroza Hoque Rimu
# CONTRIBUTOR: Grace Pranto Bairagee - GPS test scenarios
# ============================================
class GPSAPITest(TestCase):
    """Tests for GPS update and live tracking endpoints."""
    
    def setUp(self):
        self.client = Client()
        self.bus = Bus.objects.create(
            name='GPSTestBus', route_description='Test', color_hex='#FF0000',
        )
    
    def test_gps_update_success(self):
        response = self.client.post('/api/gps/update/',
            json.dumps({
                'bus_id': self.bus.id, 'latitude': 23.8223,
                'longitude': 90.3654, 'accuracy': 10, 'speed': 5.5,
            }),
            content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.bus.refresh_from_db()
        self.assertAlmostEqual(self.bus.current_lat, 23.8223)
    
    def test_gps_update_invalid_bus(self):
        response = self.client.post('/api/gps/update/',
            json.dumps({'bus_id': 99999, 'latitude': 23.0, 'longitude': 90.0}),
            content_type='application/json')
        self.assertEqual(response.status_code, 404)
    
    def test_gps_live_endpoint(self):
        response = self.client.get('/api/gps/live/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('buses', response.json()['data'])
