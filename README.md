# hospital-management-system-v2
Hospital Management System (HMS) V2
Project Title: Hospital Management System (HMS) V2 (Modern Application Development II)

Description: This project is a comprehensive, role-based web application designed to manage hospital operations, including patient, doctor, appointment, and treatment records. It aims to replace inefficient manual and disconnected systems with a centralized, digital solution.

Key Features:


Role-Based Access Control (RBAC): Distinct dashboards and features for Admin, Doctor, and Patient.



User Management (Admin): CRUD operations for Doctor profiles, and patient/doctor search/management.




Appointment System (Patient/Doctor/Admin): Booking, rescheduling, cancellation, and conflict prevention.



Treatment History: Doctors record diagnosis/prescriptions, and patients can view their history.



Asynchronous Jobs: Daily appointment reminders and monthly doctor activity reports using Celery/Redis.


Performance Optimization: API caching using Redis for frequently accessed data (e.g., doctor availability).

Technology Stack:


Backend API: Flask 


Frontend UI: VueJS 


Styling/UI: Bootstrap 


Database: SQLite 


Caching/Broker: Redis 


Task Queue: Celery 


Auth: JWT or Flask-Security 

Setup and Installation:

Clone the repository:

Bash

git clone [your-repo-link]
cd project_name_2FX... # (Your root project folder name)
Backend Setup (Python/Flask):

Bash

# Install Python dependencies
pip install -r backend/requirements.txt

# Ensure Redis server is running
redis-server

# Setup the database (MUST be done programmatically)
python backend/seed_data.py # (or similar script to create tables and pre-create Admin) 

# Start Celery components
celery -A app.celery worker -l info
celery -A app.celery beat -l info

# Run the Flask API server
python backend/app.py
Frontend Setup (VueJS):

Bash

cd frontend
# Install Node/Vue dependencies
npm install

# Run the Vue development server
npm run serve
Access:

Backend API: http://127.0.0.1:5000 (Default Flask port)

Frontend UI: http://localhost:8080 (Default Vue port)
