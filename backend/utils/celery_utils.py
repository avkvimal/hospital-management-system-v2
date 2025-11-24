# backend/celery_utils.py
from celery import Celery
from flask import Flask
from celery.schedules import crontab

def make_celery(app: Flask):
    celery = Celery(
        app.import_name,
        broker=app.config['CELERY_BROKER_URL'],
        backend=app.config['CELERY_RESULT_BACKEND']
    )
    celery.conf.update(app.config)

    celery.conf.beat_schedule = {
        'send-daily-reminders': {
            'task': 'tasks.send_daily_reminders',
            'schedule': crontab(hour=7, minute=0),  # daily at 7:00 AM
        },
        'monthly-report-job': {
            'task': 'tasks.generate_monthly_report',
            'schedule': crontab(day_of_month=1, hour=1, minute=0),  # first of month at 1:00 AM
        },
    }

    TaskBase = celery.Task

    class ContextTask(TaskBase):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return TaskBase.__call__(self, *args, **kwargs)
    celery.Task = ContextTask
    return celery
