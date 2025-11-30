from celery import shared_task
from flask_mail import Message
from datetime import datetime, date, timedelta
import csv
from io import StringIO
import logging
from controllers.extensions import db, cache, mail
from models.appointment import Appointment
from models.doctor import Doctor
from models.treatment import Treatment
from datetime import datetime
import pytz

# Configure logger
logger = logging.getLogger(__name__)

# 1. DAILY REMINDER JOB
@shared_task(ignore_result=True)
def send_daily_appointment_reminders():
    """Send reminder emails to patients with appointments today"""
    try:
        ist = pytz.timezone('Asia/Kolkata')
        today = datetime.now(ist).date()
        appointments_today = Appointment.query.filter(
            db.func.date(Appointment.appointment_datetime) == today,
            Appointment.status == 'booked'
        ).all()

        sent_count = 0
        
        with mail.connect() as conn:
            for appt in appointments_today:
                try:
                    patient = appt.patient_profile.user if appt.patient_profile else None
                    doctor = appt.doctor.user if appt.doctor else None

                    if not patient or not patient.email:
                        continue

                    subject = f"Reminder: Your Appointment Today at {appt.appointment_datetime.strftime('%I:%M %p')}"
                    body = f"Dear {patient.name},\n\nReminder for your appointment with Dr. {doctor.name} at {appt.appointment_datetime.strftime('%H:%M')}.\n\nLeopardo HMS"

                    msg = Message(subject=subject, recipients=[patient.email], body=body)
                    conn.send(msg)
                    sent_count += 1
                except Exception as e:
                    logger.error(f"Failed to send reminder for Appt ID {appt.id}: {str(e)}")

        logger.info(f"Daily Reminders: Sent {sent_count}/{len(appointments_today)}")
        return f"Daily Reminders: Sent {sent_count}/{len(appointments_today)}"
            
    except Exception as e:
        logger.error(f"Daily reminder task failed: {str(e)}", exc_info=True)
        return {'status': 'failed', 'error': str(e)}


# 2. MONTHLY DOCTOR REPORT
@shared_task(ignore_result=True)
def generate_monthly_doctor_report():
    """Generate and email monthly reports to all doctors"""
    try:
        # Get last month's date range
        ist = pytz.timezone('Asia/Kolkata')
        today = datetime.now(ist).date()
        first_day_current_month = today.replace(day=1)
        last_day_prev_month = first_day_current_month - timedelta(days=1)
        first_day_prev_month = last_day_prev_month.replace(day=1)
        
        doctors = Doctor.query.all()
        reports_sent = 0
        
        with mail.connect() as conn:
            for doctor in doctors:
                try:
                    # Get doctor's appointments for last month
                    appointments = Appointment.query.filter(
                        Appointment.doctor_id == doctor.id,
                        Appointment.appointment_datetime >= first_day_prev_month,
                        Appointment.appointment_datetime < first_day_current_month,
                        Appointment.status.in_(['completed', 'cancelled', 'booked'])
                    ).all()
                    
                    # Calculate statistics
                    total_appointments = len(appointments)
                    completed = sum(1 for a in appointments if a.status == 'completed')
                    cancelled = sum(1 for a in appointments if a.status == 'cancelled')
                    
                    # Get treatments provided
                    treatment_count = Treatment.query.join(Appointment).filter(
                        Appointment.doctor_id == doctor.id,
                        Appointment.appointment_datetime >= first_day_prev_month,
                        Appointment.appointment_datetime <= last_day_prev_month
                    ).count()
                    
                    # Generate HTML Report
                    month_name = last_day_prev_month.strftime('%B %Y')
                    html_body = f"""
                    <html>
                    <head>
                        <style>
                            body {{ font-family: Arial, sans-serif; }}
                            .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
                            .content {{ padding: 20px; }}
                            .stats {{ background-color: #f9f9f9; padding: 15px; border-radius: 5px; margin: 10px 0; }}
                            .stat-item {{ padding: 10px; border-bottom: 1px solid #ddd; }}
                            .footer {{ text-align: center; padding: 20px; color: #666; }}
                        </style>
                    </head>
                    <body>
                        <div class="header">
                            <h1>Monthly Activity Report</h1>
                            <p>{month_name}</p>
                        </div>
                        <div class="content">
                            <h2>Dear Dr. {doctor.user.name},</h2>
                            <p>Here is your monthly activity summary for {month_name}:</p>
                            
                            <div class="stats">
                                <div class="stat-item"><strong>Total Appointments:</strong> {total_appointments}</div>
                                <div class="stat-item"><strong>Completed:</strong> {completed}</div>
                                <div class="stat-item"><strong>Cancelled:</strong> {cancelled}</div>
                                <div class="stat-item"><strong>Treatments Provided:</strong> {treatment_count}</div>
                                <div class="stat-item"><strong>Completion Rate:</strong> {(completed/total_appointments*100 if total_appointments > 0 else 0):.1f}%</div>
                            </div>
                            
                            <p>Thank you for your continued service to our patients.</p>
                        </div>
                        <div class="footer">
                            <p>Leopardo Hospital Management System</p>
                            <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
                        </div>
                    </body>
                    </html>
                    """
                    
                    # Send email
                    if doctor.user and doctor.user.email:
                        msg = Message(
                            subject=f"Monthly Report - {month_name}",
                            recipients=[doctor.user.email],
                            html=html_body
                        )
                        conn.send(msg)
                        reports_sent += 1
                        logger.info(f"Report sent to Dr. {doctor.user.name} ({doctor.user.email})")
                        
                except Exception as e:
                    logger.error(f"Failed to generate report for Doctor ID {doctor.id}: {str(e)}")
        
        logger.info(f"Monthly Reports: Sent {reports_sent}/{len(doctors)}")
        return f"Monthly Reports: Sent {reports_sent}/{len(doctors)}"
        
    except Exception as e:
        logger.error(f"Monthly report task failed: {str(e)}", exc_info=True)
        return {'status': 'failed', 'error': str(e)}


# 3. USER-TRIGGERED CSV EXPORT
@shared_task(bind=True)
def export_patient_history_csv(self, patient_id, email, name):
    """Generate CSV of patient's full history and email it"""
    try:
        logger.info(f"=== EXPORT TASK STARTED for {email} ===")
        
        # Fetch appointments
        appointments = Appointment.query.filter_by(patient_id=patient_id)\
            .order_by(Appointment.appointment_datetime.desc()).all()

        if not appointments:
            # Send a notification email saying no data was found
            msg = Message(
                subject="Your Medical History Export (No Data)",
                recipients=[email],
                body=f"Dear {name},\n\nWe attempted to generate your medical history, but no appointments were found."
            )
            mail.send(msg)
            return {'status': 'warning', 'message': 'No data found, notification sent.'}

        # Create CSV in Memory
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['Date', 'Time', 'Doctor', 'Status', 'Diagnosis', 'Prescription', 'Notes'])

        for appt in appointments:
            treatment = appt.treatments[0] if appt.treatments else None 
            doctor_name = appt.doctor.user.name if appt.doctor and appt.doctor.user else "Unknown"
            
            writer.writerow([
                appt.appointment_datetime.strftime("%Y-%m-%d"),
                appt.appointment_datetime.strftime("%H:%M"),
                doctor_name,
                appt.status,
                treatment.diagnosis if treatment else '-',
                treatment.prescription if treatment else '-',
                treatment.notes if treatment else '-'
            ])

        # Send Email
        csv_content = output.getvalue().encode('utf-8')
        filename = f"History_{datetime.now().strftime('%Y%m%d')}.csv"

        msg = Message(
            subject="Your Medical History Export",
            recipients=[email],
            body=f"Dear {name},\n\nPlease find your medical history attached."
        )
        msg.attach(filename, "text/csv", csv_content)
        mail.send(msg)
        
        logger.info(f"Email sent successfully to {email}")
        return {'status': 'success'}
            
    except Exception as e:
        logger.error(f"Export task failed: {str(e)}", exc_info=True)
        # Optional: Enable retry on failure
        # self.retry(countdown=60, max_retries=3, exc=e)
        return {'status': 'failed', 'error': str(e)}