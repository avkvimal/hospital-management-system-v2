from celery import Celery, shared_task
from flask_mail import Message
from datetime import datetime, date, timedelta
import csv
from io import StringIO
import os
import logging

# Import extensions and models
from controllers.extensions import db, mail
from models.appointment import Appointment
from models.doctor import Doctor
from models.user import User

# Configure logger
logger = logging.getLogger(__name__)

# Helper to get App Context (Crucial for Celery)
def get_app():
    from app import app
    return app

# 1. DAILY REMINDER JOB – Runs every morning
@shared_task
def send_daily_appointment_reminders():
    """Send reminder emails to patients with appointments today"""
    app = get_app()
    with app.app_context(): # <--- CRITICAL FIX
        today = date.today()
        # Filter appointments for today
        appointments_today = Appointment.query.filter(
            db.func.date(Appointment.appointment_datetime) == today,
            Appointment.status == 'booked'
        ).all()

        sent_count = 0
        
        # We use a single connection for efficiency
        with mail.connect() as conn:
            for appt in appointments_today:
                try:
                    patient = appt.patient_profile.user if appt.patient_profile else None
                    doctor = appt.doctor.user if appt.doctor else None

                    if not patient or not patient.email:
                        continue

                    subject = f"Reminder: Your Appointment Today at {appt.appointment_datetime.strftime('%I:%M %p')}"
                    body = f"""Dear {patient.name},

This is a friendly reminder for your scheduled appointment today:

Doctor: Dr. {doctor.name if doctor else 'N/A'}
Time: {appt.appointment_datetime.strftime('%d %B %Y, %I:%M %p')}
Location: Leopardo Hospital

Please arrive 10 minutes early.

Thank you,
Leopardo HMS Team"""

                    msg = Message(
                        subject=subject,
                        recipients=[patient.email],
                        body=body
                    )
                    
                    conn.send(msg)
                    sent_count += 1
                    logger.info(f"Reminder sent to {patient.email}")
                except Exception as e:
                    logger.error(f"Failed to send reminder for Appt ID {appt.id}: {str(e)}")

        return f"Daily Reminders: Sent {sent_count}/{len(appointments_today)}"

# 2. MONTHLY DOCTOR ACTIVITY REPORT
@shared_task
def generate_monthly_doctor_report():
    """Generate and email monthly activity report for each doctor"""
    app = get_app()
    with app.app_context(): # <--- CRITICAL FIX
        today = date.today()
        # Calculate first and last day of previous month
        first_day_curr_month = today.replace(day=1)
        last_day_prev_month = first_day_curr_month - timedelta(days=1)
        first_day_prev_month = last_day_prev_month.replace(day=1)
        
        report_month_str = first_day_prev_month.strftime("%B %Y")
        
        doctors = Doctor.query.all()
        report_count = 0

        for doctor in doctors:
            try:
                user = doctor.user
                if not user or not user.email:
                    continue

                # Fetch appointments in the date range
                appts = Appointment.query.filter(
                    Appointment.doctor_id == doctor.id,
                    Appointment.appointment_datetime >= first_day_prev_month,
                    Appointment.appointment_datetime <= last_day_prev_month
                ).all()

                completed_count = len([a for a in appts if a.status == 'completed'])
                cancelled_count = len([a for a in appts if a.status == 'cancelled'])
                total_appts = len(appts)
                completion_rate = round((completed_count / total_appts * 100), 1) if total_appts > 0 else 0

                # Build HTML Report
                html_body = f"""
                <h2>Monthly Activity Report - {report_month_str}</h2>
                <p>Dear Dr. {user.name},</p>
                <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse;">
                    <tr><th>Total Appointments</th><th>Completed</th><th>Cancelled</th><th>Success Rate</th></tr>
                    <tr>
                        <td>{total_appts}</td>
                        <td style="color:green">{completed_count}</td>
                        <td style="color:red">{cancelled_count}</td>
                        <td>{completion_rate}%</td>
                    </tr>
                </table>
                <p>Thank you for your hard work!</p>
                """

                msg = Message(
                    subject=f"Monthly Report - {report_month_str}",
                    recipients=[user.email],
                    html=html_body
                )
                mail.send(msg)
                report_count += 1
            except Exception as e:
                logger.error(f"Failed to send report to Doc ID {doctor.id}: {e}")

        return f"Monthly Reports: Sent to {report_count} doctors"

# 3. USER-TRIGGERED CSV EXPORT
@shared_task(bind=True)
def export_patient_history_csv(self, patient_id, email, name):
    """Generate CSV of patient's full history and email it"""
    app = get_app()
    with app.app_context(): # <--- CRITICAL FIX
        try:
            # Fetch appointments
            appointments = Appointment.query.filter_by(patient_id=patient_id)\
                .order_by(Appointment.appointment_datetime.desc()).all()

            # Create CSV in Memory
            output = StringIO()
            writer = csv.writer(output)

            writer.writerow(['Date', 'Time', 'Doctor', 'Status', 'Diagnosis', 'Prescription', 'Notes'])

            for appt in appointments:
                treatment = appt.treatments[0] if appt.treatments else None
                doctor_name = appt.doctor.user.name if appt.doctor else "Unknown"

                writer.writerow([
                    appt.appointment_datetime.strftime("%Y-%m-%d"),
                    appt.appointment_datetime.strftime("%H:%M"),
                    doctor_name,
                    appt.status,
                    treatment.diagnosis if treatment else '-',
                    treatment.prescription if treatment else '-',
                    treatment.notes if treatment else '-'
                ])

            # Prepare Email
            csv_content = output.getvalue().encode('utf-8')
            filename = f"History_{name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.csv"

            msg = Message(
                subject="Your Medical History Export",
                recipients=[email],
                body=f"Dear {name},\n\nPlease find your medical history attached.\n\nRegards,\nLeopardo HMS"
            )
            
            msg.attach(filename, "text/csv", csv_content)
            mail.send(msg)

            return {'status': 'success', 'file': filename}

        except Exception as e:
            logger.error(f"Export failed: {str(e)}")
            # Retry logic: retry in 60s, max 3 times
            self.retry(countdown=60, max_retries=3, exc=e)