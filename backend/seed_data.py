from datetime import datetime, timedelta, timezone
from app import app
from controllers.extensions import db
from models.user import User
from models.doctor import Doctor
from models.patient import PatientProfile
from models.department import Department
from models.appointment import Appointment
from models.treatment import Treatment
from werkzeug.security import generate_password_hash

def seed_database():
    with app.app_context():
        print("--- Cleaning Old Data ---")
        db.drop_all() # WARNING: This deletes everything to start fresh
        db.create_all()

        print("--- Seeding New Data ---")
        
        # 1. Departments (Matching Wireframes)
        depts_data = [
            ('Cardiology', 'CARD', 'Heart and vascular system'),
            ('Neurology', 'NEURO', 'Nervous system disorders'),
            ('Oncology', 'ONCO', 'Cancer treatment'),
            ('Dermatology', 'DERM', 'Skin, hair, and nails')
        ]
        
        dept_objs = {}
        for name, code, desc in depts_data:
            dept = Department(name=name, department_code=code, description=desc)
            db.session.add(dept)
            dept_objs[name] = dept
        
        db.session.commit() # Commit to get IDs

        # 2. Admin
        admin = User(username='admin', email='admin@hms.com', password_hash=generate_password_hash('admin123'), name='Super Admin', mobile='9999999999', pin_code='000000', role='admin')
        db.session.add(admin)

        # 3. Doctors
        doctors_data = [
            ('doctor', 'Dr. John Doe', 'Cardiology', 'DOC-001', '8888888888'),
            ('dr_strange', 'Dr. Stephen Strange', 'Neurology', 'DOC-002', '0123456789'),
            ('dr_house', 'Dr. Gregory House', 'Oncology', 'DOC-003', '9874561230')
        ]

        doc_objs = []
        for uname, name, dept_name, code, number in doctors_data:
            u = User(username=uname, email=f'{uname}@hms.com', password_hash=generate_password_hash(f'{uname}123'), name=name, mobile=number, pin_code='000000', role='doctor')
            db.session.add(u)
            db.session.flush()
            
            d = Doctor(user_id=u.id, doctor_code=code, department_id=dept_objs[dept_name].id, specialization=dept_name, consultation_fee=800.0)
            db.session.add(d)
            doc_objs.append(d)

        # 4. Patients
        patients_data = [
            ('patient', 'Tony Stark', 'O+', '9876543210'),
            ('steve', 'Steve Rogers', 'A+', '1231231230'),
            ('natasha', 'Natasha Romanoff', 'B-', '5555555555')
        ]

        pat_objs = []
        for uname, name, bg, contact in patients_data:
            # Check if user already exists to avoid crash
            if not User.query.filter_by(username=uname).first():
                u = User(username=uname, email=f'{uname}@hms.com', password_hash=generate_password_hash(f'{uname}123'), name=name, mobile=contact, pin_code='000000', role='patient')
                db.session.add(u)
                db.session.flush()
                
                p = PatientProfile(user_id=u.id, blood_group=bg, emergency_contact=contact)
                db.session.add(p)
                pat_objs.append(p)
            else:
                # If user exists, just fetch their profile for the appointment logic later
                existing_user = User.query.filter_by(username=uname).first()
                pat_objs.append(existing_user.patient_profile)
        
        db.session.commit()

        # 5. Appointments (Creating History & Upcoming)
        today = datetime.now(timezone.utc)
        
        # A. UPCOMING: Tony Stark -> Dr. Joe (Cardiology)
        a1 = Appointment(
            appointment_code='APP-001',
            patient_id=pat_objs[0].id,
            doctor_id=doc_objs[0].id, # Dr. Joe
            appointment_datetime=today + timedelta(days=2),
            status='booked',
            reason='Headaches'
        )
        db.session.add(a1)

        # B. COMPLETED (HISTORY): Steve Rogers -> Dr. House (Oncology)
        a2 = Appointment(
            appointment_code='APP-002',
            patient_id=pat_objs[1].id,
            doctor_id=doc_objs[2].id, # Dr. House
            appointment_datetime=today - timedelta(days=10),
            status='completed',
            reason='Routine Checkup'
        )
        db.session.add(a2)
        db.session.flush()
        
        # Treatment for History
        t2 = Treatment(
            appointment_id=a2.id,
            diagnosis='Benign Tumor',
            prescription='Observation only',
            notes='Patient is healthy.'
        )
        db.session.add(t2)

        # C. CANCELLED: Natasha -> Dr. John Doe (Cardiology)
        a3 = Appointment(
            appointment_code='APP-003',
            patient_id=pat_objs[2].id,
            doctor_id=doc_objs[0].id,
            appointment_datetime=today + timedelta(days=1),
            status='cancelled',
            reason='Mission conflict'
        )
        db.session.add(a3)

        tony_history_data = [
            {
                "days_ago": 30, # Visit 1 (Oldest)
                "diagnosis": "Abnormal Heartbeats",
                "prescription": "exercise daily Medicine 1",
                "notes": "Test Done: ECG. Visit Type: In-person"
            },
            {
                "days_ago": 15, # Visit 2
                "diagnosis": "Abnormal Heartbeats",
                "prescription": "exercise daily Medicine 2",
                "notes": "Test Done: ECG. Visit Type: In-person"
            },
            {
                "days_ago": 5, # Visit 3 (Recent)
                "diagnosis": "normal Heartbeats",
                "prescription": "cont. exercise Medicine 3",
                "notes": "Test Done: ECG. Visit Type: In-person"
            }
        ]

        count = 100 # Starting ID for history codes
        for visit in tony_history_data:
            # Create Completed Appointment
            hist_appt = Appointment(
                appointment_code=f'HIST-{count}',
                patient_id=pat_objs[0].id, # Tony
                doctor_id=doc_objs[0].id,  # John Doe (Cardiology)
                appointment_datetime=today - timedelta(days=visit["days_ago"]),
                status='completed',
                reason='Regular Heart Checkup'
            )
            db.session.add(hist_appt)
            db.session.flush() # Generate ID

            # Create Treatment Record
            hist_treat = Treatment(
                appointment_id=hist_appt.id,
                diagnosis=visit["diagnosis"],
                prescription=visit["prescription"],
                notes=visit["notes"]
            )
            db.session.add(hist_treat)
            count += 1

        db.session.commit()
        print("--- Database Seeded Successfully with Departments, Doctors, Patients & History ---")

if __name__ == "__main__":
    seed_database()