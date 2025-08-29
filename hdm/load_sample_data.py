import os
import django
from datetime import date, time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hdm.settings')
django.setup()

from app1.models import User, Doctor, Patient, Billing, Expense, Salary, Appointment, Prescription

# Create Admin User
admin = User.objects.create(username='Admin', email='admin@health.com', password='admin123', role='admin')

# Create Doctor
user_doc = User.objects.create(username='DrSmith', email='drsmith@health.com', password='doc123', role='doctor')
doctor = Doctor.objects.create(user=user_doc, specialization='Cardiology', contact='1234567890', email='drsmith@health.com')

# Create Patient
user_pat = User.objects.create(username='JohnDoe', email='johndoe@health.com', password='pat123', role='patient')
patient = Patient.objects.create(user=user_pat, dob='1990-01-01', gender='Male', contact='9876543210', address='123 Main St')

# Create Appointments
appt1 = Appointment.objects.create(patient=patient, doctor=doctor, date=date.today(), time=time(10, 30), status='scheduled')

# Create Prescription
Prescription.objects.create(appointment=appt1, patient=patient, doctor=doctor,
                            medication='Paracetamol', dosage='500mg', instructions='Twice a day')

# Add Billing
Billing.objects.create(patient=patient, appointment=appt1, amount=150.00)

# Add Expenses
Expense.objects.create(category='Equipment', amount=5000.00, date=date.today(), notes='New ECG machine')
Expense.objects.create(category='Maintenance', amount=1200.00, date=date.today(), notes='Building repairs')

# Add Salary
Salary.objects.create(doctor=doctor, working_hrs=160.0, final_salary=8000.00, month='April')

print("Sample data loaded successfully!")
