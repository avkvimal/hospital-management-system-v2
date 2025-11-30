from datetime import datetime, timedelta, timezone
from app import app
from controllers.extensions import db, cache
from models.user import User
from models.doctor import Doctor
from models.patient import PatientProfile
from models.department import Department
from models.appointment import Appointment
from models.treatment import Treatment
from werkzeug.security import generate_password_hash
import pytz

def seed_database():
    with app.app_context():
        print("Dropping and recreating database...")
        db.drop_all()
        db.create_all()

        print("Seeding demo data...")

        # 1. DEPARTMENTS
        departments = {
            'Cardiology': ('CARD', 'Heart and vascular system'),
            'Neurology': ('NEURO', 'Brain and nervous system'),
            'Oncology': ('ONCO', 'Cancer diagnosis and treatment'),
            'Dermatology': ('DERM', 'Skin, hair, and nail disorders'),
            'Orthopedics': ('ORTHO', 'Bone and joint care'),
            'Pediatrics': ('PEDIA', 'Child healthcare')
        }

        dept_objs = {}
        for name, (code, desc) in departments.items():
            dept = Department(name=name, department_code=code, description=desc)
            db.session.add(dept)
            dept_objs[name] = dept
        db.session.commit()

        # 2. ADMIN
        admin = User(
            username='admin',
            email='admin@hms.com',
            password_hash=generate_password_hash('admin123'),
            name='Administrator',
            mobile='9999999999',
            pin_code='110001',
            address='Hospital Admin Office',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()

        # 3. DOCTORS
        doctors_data = [
            ('doctor', 'Dr. John Doe', 'Cardiology', 'DOC-001', '9812345670', 1200.0, 22),
            ('dravkvimal', 'Dr. A V K Vimal', 'Neurology', 'DOC-002', '9823456781', 1500.0, 18),
            ('drhouse', 'Dr. Gregory House', 'Oncology', 'DOC-003', '9834567892', 1800.0, 7),
            ('drsmith', 'Dr. Emily Smith', 'Dermatology', 'DOC-004', '9845678903', 900.0, 6),
            ('drbones', 'Dr. Leonard McCoy', 'Orthopedics', 'DOC-005', '9856789014', 1100.0, 9),
            ('drzipp', 'Dr. Zipporah', 'Pediatrics', 'DOC-006', '9867890125', 800.0, 18),
        ]

        # Helper to generate availability for next 7 days (New List Format)
        def generate_availability():
            avail_list = []
            ist = pytz.timezone('Asia/Kolkata')
            today = datetime.now(ist).date()
            for i in range(7):
                current_day = today + timedelta(days=i)
                avail_list.append({
                    "date": current_day.strftime('%Y-%m-%d'),
                    "slots": ["08:00 - 12:00", "16:00 - 21:00"] # Default: Both slots available
                })
            return avail_list

        doc_objs = []
        for uname, name, dept, code, mobile, fee, exp in doctors_data:
            user = User(
                username=uname,
                email=f'{uname}@hms.com',
                password_hash=generate_password_hash(f'{uname}123'),
                name=name,
                mobile=mobile,
                pin_code='600001',
                address=f"{name}'s Clinic",
                role='doctor'
            )
            db.session.add(user)
            db.session.flush()

            doctor = Doctor(
                user_id=user.id,
                doctor_code=code,
                department_id=dept_objs[dept].id,
                specialization=dept,
                consultation_fee=fee,
                experience_years=exp,
                availability=generate_availability()
            )
            db.session.add(doctor)
            doc_objs.append(doctor)
        
        db.session.commit()

        # 4. PATIENTS
        patients_data = [
            ('patient', 'Tony Stark', 'O+', '9711111111'),
            ('steve', 'Steve Rogers', 'A+', '9712222222'),
            ('natasha', 'Natasha Romanoff', 'B-', '9713333333'),
            ('bruce', 'Bruce Wayne', 'AB+', '9714444444'),
            ('user', 'Diana Prince', 'A-', '9715555555'),
            ('peter', 'Peter Parker', 'O-', '9716666666'),
            ('wanda', 'Wanda Maximoff', 'B+', '9717777777'),
            ('clark', 'Clark Kent', 'A+', '9718888888'),
        ]

        pat_profiles = []
        for uname, name, bg, mobile in patients_data:
            user = User(
                username=uname,
                email=f'{uname}@hms.com',
                password_hash=generate_password_hash(f'{uname}123'),
                name=name,
                mobile=mobile,
                pin_code='110001',
                address=f"{name}'s Home, Delhi",
                role='patient'
            )
            db.session.add(user)
            db.session.flush()

            profile = PatientProfile(
                user_id=user.id,
                blood_group=bg,
                emergency_contact=mobile,
                allergies='Peanuts' if uname == 'peter' else 'None',
                insurance_provider='National Health Insurance'
            )
            db.session.add(profile)
            pat_profiles.append(profile)

            db.session.commit()

        # 5. APPOINTMENTS & TREATMENTS
        now = datetime.now(pytz.timezone('Asia/Kolkata'))
        appt_count = 1

        def create_appt(patient_idx, doctor_idx, days_offset, status='booked', paid=False):
            nonlocal appt_count, pat_profiles, doc_objs
                
            base_time = now + timedelta(days=days_offset)
            date_str = base_time.strftime('%Y-%m-%d')
                
            # Use 16:00 for seeded appointments
            appt_time = base_time.replace(hour=16, minute=0, second=0, microsecond=0)

            appt = Appointment(
                appointment_code=f"APP-{str(appt_count).zfill(4)}",
                patient_id=pat_profiles[patient_idx].id,
                doctor_id=doc_objs[doctor_idx].id,
                appointment_datetime=appt_time,
                status=status,
                reason="Routine Checkup" if status == 'completed' else "Consultation"
            )
            db.session.add(appt)
            db.session.commit() # Commit first to get ID and relationships

            if status in ['booked', 'in_progress', 'completed']:
                doctor = doc_objs[doctor_idx]
                # Re-fetch fresh availability
                avail_list = doctor.availability
                
                # Find the day
                for day_record in avail_list:
                    if day_record['date'] == date_str:
                        # Filter out the slot that matches 16:00
                        # Matches "16:00 - 21:00" or just "16:00"
                        original_slots = day_record['slots']
                        new_slots = [s for s in original_slots if not s.startswith("16:00")]
                        
                        if len(original_slots) != len(new_slots):
                            day_record['slots'] = new_slots
                            # Force update
                            Doctor.query.filter_by(id=doctor.id).update({'availability': avail_list})
                            db.session.commit()
                            print(f"   -> Booked & Removed slot 16:00 for Dr. {doctor.doctor_code} on {date_str}")
        
            if status == 'completed':
                treatment = Treatment(
                    appointment_id=appt.id,
                    diagnosis=f"Diagnosis: {'Cardiac evaluation' if doctor_idx == 0 else 'General consultation'}",
                    prescription=f"Medication: {'Aspirin 100mg' if doctor_idx == 0 else 'Paracetamol 500mg'}",
                    notes=f"Patient condition stable. Follow-up in 30 days.",
                    treatment_date=appt_time.date(),
                    follow_up_required=True,
                    follow_up_date=(appt_time + timedelta(days=30)).date()
                )
                db.session.add(treatment)
                db.session.commit()
                print(f"   -> Treatment created for {appt.appointment_code}")

            appt_count += 1

        # Upcoming
        create_appt(0, 0, 1)        # patient → Cardiology (Tomorrow)
        create_appt(1, 2, 2)        # Steve → Oncology (Day after)
        create_appt(2, 1, 3)        # Natasha → Neurology

        # Completed + Paid
        create_appt(0, 0, -7, 'completed', paid=True)
        create_appt(3, 3, -15, 'completed', paid=True)

        # Completed + NOT Paid
        create_appt(4, 4, -3, 'completed', paid=False)   # Diana → Ortho
        create_appt(5, 0, -5, 'completed', paid=False)   # Peter → Cardio

        # Cancelled
        create_appt(6, 1, -1, 'cancelled')

        # Patient's History (Bulk)
        for days in [30, 60, 90]:
            create_appt(0, 0, -days, 'completed', paid=True)

        db.session.commit()

        print("Database seeded successfully!")
        print("Login Credentials:")
        print("   Admin   → admin / admin123")
        print("   Doctor  → doctor / doctor123")
        print("   Patient → patient / patient123   (has paid + unpaid bills)")
        print("   Patient → user / user123  (has unpaid bill → payment button visible)")

if __name__ == "__main__":
    seed_database()