# backend/tasks.py
from celery_utils import celery
from models import Appointment, User
import csv
import os
from datetime import datetime
from flask_mail import Mail, Message

@celery.task
def send_daily_reminders():
    """Send daily appointment reminders to patients."""
    # Query today's appointments and send reminders
    # You can use Flask-Mail or another mail API here
    appointments = Appointment.query.filter(Appointment.appointment_date == datetime.utcnow().date()).all()
    mail = Mail()
    for appt in appointments:
        patient = User.query.get(appt.patient_id)
        if patient:
            msg = Message(
                subject="Appointment Reminder",
                body=f"Dear {patient.name}, you have an appointment today.",
                recipients=[patient.email]
            )
            mail.send(msg)

@celery.task
def generate_monthly_report():
    """Export monthly summary as CSV."""
    now = datetime.utcnow()
    month = now.month
    appointments = Appointment.query.filter(Appointment.appointment_date.month == month).all()
    filename = f'reports/monthly_report_{now.strftime("%Y_%m")}.csv'
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['ID', 'Patient', 'Doctor', 'Date', 'Status', 'Reason'])
        for appt in appointments:
            patient = User.query.get(appt.patient_id)
            writer.writerow([
                appt.id,
                patient.name if patient else "",
                appt.doctor_profile_id,   # add lookup for doctor name if needed
                appt.appointment_date,
                appt.status,
                appt.reason
            ])
    return filename

@celery.task
def export_all_appointments_csv():
    """Export all appointments as CSV and store the file."""
    appointments = Appointment.query.all()
    filename = f'reports/all_appointments_{datetime.utcnow().strftime("%Y_%m_%d_%H%M%S")}.csv'
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['ID', 'Patient', 'Doctor', 'Date', 'Status', 'Reason'])
        for appt in appointments:
            patient = User.query.get(appt.patient_id)
            writer.writerow([
                appt.id,
                patient.name if patient else "",
                appt.doctor_profile_id,
                appt.appointment_date,
                appt.status,
                appt.reason
            ])
    return filename
