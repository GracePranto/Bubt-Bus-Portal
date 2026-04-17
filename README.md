# BUBT Bus Portal

A real-time bus tracking and information portal for BUBT students.

## Setup
1. Create virtual environment: `python -m venv venv`
2. Activate: `venv\Scripts\activate`
3. Install: `pip install -r requirements.txt`
4. Migrate: `python manage.py migrate`
5. Seed data: `python manage.py shell < portal/seed.py`
6. Run: `python manage.py runserver`
