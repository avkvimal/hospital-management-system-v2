@echo off
echo ==========================================
echo   STARTING HOSPITAL MANAGEMENT SYSTEM
echo ==========================================

:: 1. Navigate to Backend and Activate Venv
cd backend
call venv\Scripts\activate

:: 2. Seed Database (Waits until finished)
echo Seeding Database...
python seed_data.py
echo Database Seeded!

:: 3. Start Flask API (New Window)
echo Starting Flask API...
start "Flask API" cmd /k "call venv\Scripts\activate && python app.py"

:: 4. Start Celery Worker (New Window)
echo Starting Celery Worker...
start "Celery Worker" cmd /k "call venv\Scripts\activate && celery -A app.celery worker --loglevel=info -P eventlet"

:: 5. Start Celery Beat Scheduler (New Window)
echo Starting Celery Beat...
start "Celery Beat" cmd /k "call venv\Scripts\activate && celery -A app.celery beat --loglevel=info"

:: 6. Start Vue Frontend (Current Window)
cd ../frontend
echo Starting Vue Frontend...
npm run dev