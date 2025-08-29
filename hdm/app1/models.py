from django.db import models
import random
import string

# ID Generators
def generate_id(prefix, length=6):
    return prefix + ''.join(random.choices(string.digits, k=length))

def generate_patient_id(): return generate_id('p')
def generate_doctor_id(): return generate_id('d')
def generate_appointment_id(): return generate_id('a')
def generate_prescription_id(): return generate_id('rx')
def generate_salary_id(): return generate_id('s')
def generate_billing_id(): return generate_id('b')
def generate_expense_id(): return generate_id('e')

# MODELS

class User(models.Model):
    ROLE_CHOICES = [('patient', 'Patient'), ('doctor', 'Doctor'), ('admin', 'Admin')]
    username = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.username} ({self.role})"


class Doctor(models.Model):
    doctor_id = models.CharField(primary_key=True, default=generate_doctor_id, editable=False, max_length=10)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=50)
    contact = models.CharField(max_length=12)
    email = models.EmailField(max_length=50)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.specialization}"


class Patient(models.Model):
    patient_id = models.CharField(primary_key=True, default=generate_patient_id, editable=False, max_length=10)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    dob = models.DateField()
    gender = models.CharField(max_length=10)
    contact = models.CharField(max_length=15)
    address = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.user.username} ({self.patient_id})"


class Availability(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    available_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.doctor.user.username} - {self.available_date}"


class Appointment(models.Model):
    STATUS_CHOICES = [('completed', 'Completed'), ('scheduled', 'Scheduled'), ('cancelled', 'Cancelled')]
    appointment_id = models.CharField(primary_key=True, default=generate_appointment_id, editable=False, max_length=10)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE,related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE,related_name='doctor_appointments')
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES)


class Prescription(models.Model):
    presc_id = models.CharField(primary_key=True, default=generate_prescription_id, editable=False, max_length=10)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    medication = models.TextField()
    dosage = models.TextField()
    instructions = models.TextField()


class ConsultationNote(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    symptoms = models.TextField()
    diagnosis = models.TextField()
    notes = models.TextField()


class Feedback(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comments = models.TextField()
    date = models.DateField()


class Salary(models.Model):
    salary_id = models.CharField(primary_key=True, default=generate_salary_id, editable=False, max_length=10)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='salary_records')
    working_hrs = models.DecimalField(max_digits=10, decimal_places=2)
    final_salary = models.DecimalField(max_digits=10, decimal_places=2)
    month = models.CharField(max_length=20)


class Expense(models.Model):
    exp_id = models.CharField(primary_key=True, default=generate_expense_id, editable=False, max_length=10)
    category = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()
    notes = models.TextField()


class Billing(models.Model):
    billing_id = models.CharField(primary_key=True, default=generate_billing_id, editable=False, max_length=10)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=20, decimal_places=2)
    date = models.DateField(auto_now_add=True)
