# backend/celery_utils.py
from celery import Celery
from flask import Flask
from celery.schedules import crontab

def make_celery(app: Flask):
    """
    Factory function to create Celery instance integrated with Flask app.
    Provides app context to tasks for accessing DB, Mail, etc.
    """
    celery = Celery(
        app.import_name,
        broker=app.config.get('CELERY_BROKER_URL'),
        backend=app.config.get('CELERY_RESULT_BACKEND'),
        include=['utils.tasks']  
    )
    
    celery.conf.update(app.config)
    celery.conf.timezone = 'Asia/Kolkata' 
    
    # Beat Schedule
    celery.conf.CELERYBEAT_SCHEDULE = {
        'send-daily-reminders': {
            'task': 'utils.tasks.send_daily_appointment_reminders', 
            'schedule': crontab(hour=7, minute=0),
        },
        'monthly-report-job': {
            'task': 'utils.tasks.generate_monthly_doctor_report',
            'schedule': crontab(day_of_month=1, hour=1, minute=0),
        },
    }

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    
    celery.Task = ContextTask
    return celery