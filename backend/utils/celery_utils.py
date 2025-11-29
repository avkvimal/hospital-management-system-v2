# backend/celery_utils.py
from celery import Celery
from flask import Flask
# from celery.schedules import crontab # No longer needed here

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
    
    # Update Celery config from Flask config (uses uppercase keys like CELERY_TIMEZONE)
    celery.conf.update(app.config)
    
    class ContextTask(celery.Task):
        """
        Custom Task class that wraps execution within a Flask application context.
        """
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    
    celery.Task = ContextTask
    return celery
