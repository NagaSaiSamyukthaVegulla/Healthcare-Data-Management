from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import Sum
from .forms import UserRegistrationForm, DoctorRegistrationForm, PatientRegistrationForm, LoginForm
from .models import User, Doctor, Patient, Appointment, Billing, Expense, Salary, Prescription, Availability, ConsultationNote, Feedback
from django import forms

# Home Page
def home(request):
    return render(request, 'home.html')


# Registration View
def register(request):
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        doctor_form = DoctorRegistrationForm(request.POST)
        patient_form = PatientRegistrationForm(request.POST)

        if user_form.is_valid():
            user = user_form.save(commit=False)
            user.password = user_form.cleaned_data['password']  # Note: Use hashing for production
            user.save()

            # Save doctor or patient extra info
            if user.role == 'doctor' and doctor_form.is_valid():
                Doctor.objects.create(user=user, **doctor_form.cleaned_data)
            elif user.role == 'patient' and patient_form.is_valid():
                Patient.objects.create(user=user, **patient_form.cleaned_data)

            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        user_form = UserRegistrationForm()
        doctor_form = DoctorRegistrationForm()
        patient_form = PatientRegistrationForm()

    return render(request, 'register.html', {
        'user_form': user_form,
        'doctor_form': doctor_form,
        'patient_form': patient_form
    })


# Login View
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            try:
                user = User.objects.get(email=email, password=password)
                request.session['user_id'] = user.id
                request.session['role'] = user.role
                # Redirect based on role
                if user.role == 'admin':
                    return redirect('admin_dashboard')
                elif user.role == 'doctor':
                    return redirect('doctor_dashboard')
                elif user.role == 'patient':
                    return redirect('patient_dashboard')
            except User.DoesNotExist:
                messages.error(request, 'Invalid credentials!')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})


# Logout View
def logout_view(request):
    request.session.flush()
    return redirect('login')


# Admin Dashboard
def admin_dashboard(request):
    if request.session.get('role') != 'admin':
        return redirect('login')

    total_billing = Billing.objects.aggregate(total=Sum('amount'))['total'] or 0
    total_expenses = Expense.objects.aggregate(total=Sum('amount'))['total'] or 0
    total_salaries = Salary.objects.aggregate(total=Sum('final_salary'))['total'] or 0

    context = {
        'total_billing': total_billing,
        'total_expenses': total_expenses,
        'total_salaries': total_salaries
    }
    return render(request, 'admin_dashboard.html', context)


# Doctor Dashboard
def doctor_dashboard(request):
    if request.session.get('role') != 'doctor':
        return redirect('login')

    doctor = Doctor.objects.get(user_id=request.session.get('user_id'))
    appointments = Appointment.objects.filter(doctor=doctor)
    # Get unique patients for this doctor
    patients = Patient.objects.filter(appointments__doctor=doctor).distinct()
    prescriptions = Prescription.objects.filter(doctor=doctor)
    salaries = Salary.objects.filter(doctor=doctor)

    return render(request, 'doctor_dashboard.html', {
        'appointments': appointments,
        'patients': patients,
        'prescriptions': prescriptions,
        'salaries': salaries
    })


# Patient Dashboard
def patient_dashboard(request):
    if request.session.get('role') != 'patient':
        return redirect('login')

    patient = Patient.objects.get(user_id=request.session.get('user_id'))
    appointments = Appointment.objects.filter(patient=patient)
    prescriptions = Prescription.objects.filter(patient=patient)
    billings = Billing.objects.filter(patient=patient)

    return render(request, 'patient_dashboard.html', {
        'appointments': appointments,
        'prescriptions': prescriptions,
        'billings': billings
    })

class AvailabilityForm(forms.ModelForm):
    class Meta:
        model = Availability
        fields = ['available_date', 'start_time', 'end_time']

class BookAppointmentForm(forms.Form):
    doctor = forms.ModelChoiceField(queryset=Doctor.objects.filter(is_active=True))
    slot = forms.ChoiceField(choices=[])  # Will be set dynamically in the view

# Doctor adds availability

def doctor_availability(request):
    if request.session.get('role') != 'doctor':
        return redirect('login')
    doctor = Doctor.objects.get(user_id=request.session.get('user_id'))
    if request.method == 'POST':
        form = AvailabilityForm(request.POST)
        if form.is_valid():
            avail = form.save(commit=False)
            avail.doctor = doctor
            avail.save()
            messages.success(request, 'Availability added!')
            return redirect('doctor_availability')
    else:
        form = AvailabilityForm()
    availabilities = Availability.objects.filter(doctor=doctor)
    return render(request, 'doctor_availability.html', {'form': form, 'availabilities': availabilities})

# Patient books appointment

def book_appointment(request):
    if request.session.get('role') != 'patient':
        return redirect('login')
    patient = Patient.objects.get(user_id=request.session.get('user_id'))
    doctors = Doctor.objects.filter(is_active=True)
    selected_doctor = None
    slots = []
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        selected_doctor = Doctor.objects.get(pk=doctor_id)
        slots = Availability.objects.filter(doctor=selected_doctor)
        if 'slot' in request.POST:
            slot_id = request.POST.get('slot')
            slot = Availability.objects.get(pk=slot_id)
            # Create appointment
            Appointment.objects.create(
                patient=patient,
                doctor=selected_doctor,
                date=slot.available_date,
                time=slot.start_time,
                status='scheduled'
            )
            slot.delete()  # Remove slot after booking
            messages.success(request, 'Appointment booked!')
            return redirect('patient_dashboard')
    return render(request, 'book_appointment.html', {
        'doctors': doctors,
        'slots': slots,
        'selected_doctor': selected_doctor
    })

class PrescriptionNoteForm(forms.Form):
    medication = forms.CharField(widget=forms.Textarea)
    dosage = forms.CharField(widget=forms.Textarea)
    instructions = forms.CharField(widget=forms.Textarea)
    symptoms = forms.CharField(widget=forms.Textarea)
    diagnosis = forms.CharField(widget=forms.Textarea)
    notes = forms.CharField(widget=forms.Textarea)


def add_prescription_note(request, appointment_id):
    if request.session.get('role') != 'doctor':
        return redirect('login')
    doctor = Doctor.objects.get(user_id=request.session.get('user_id'))
    appointment = Appointment.objects.get(pk=appointment_id, doctor=doctor)
    patient = appointment.patient
    # Only allow if appointment is completed and no prescription exists
    if appointment.status != 'completed' or Prescription.objects.filter(appointment=appointment).exists():
        messages.error(request, 'Cannot add prescription/note for this appointment.')
        return redirect('doctor_dashboard')
    if request.method == 'POST':
        form = PrescriptionNoteForm(request.POST)
        if form.is_valid():
            Prescription.objects.create(
                appointment=appointment,
                patient=patient,
                doctor=doctor,
                medication=form.cleaned_data['medication'],
                dosage=form.cleaned_data['dosage'],
                instructions=form.cleaned_data['instructions']
            )
            ConsultationNote.objects.create(
                appointment=appointment,
                patient=patient,
                symptoms=form.cleaned_data['symptoms'],
                diagnosis=form.cleaned_data['diagnosis'],
                notes=form.cleaned_data['notes']
            )
            messages.success(request, 'Prescription and note added!')
            return redirect('doctor_dashboard')
    else:
        form = PrescriptionNoteForm()
    return render(request, 'add_prescription_note.html', {'form': form, 'appointment': appointment, 'patient': patient})

def mark_appointment_completed(request, appointment_id):
    if request.session.get('role') != 'doctor':
        return redirect('login')
    doctor = Doctor.objects.get(user_id=request.session.get('user_id'))
    appointment = Appointment.objects.get(pk=appointment_id, doctor=doctor)
    if appointment.status == 'scheduled':
        appointment.status = 'completed'
        appointment.save()
        messages.success(request, 'Appointment marked as completed.')
    else:
        messages.error(request, 'Cannot mark this appointment as completed.')
    return redirect('doctor_dashboard')

def cancel_appointment(request, appointment_id):
    user_id = request.session.get('user_id')
    role = request.session.get('role')
    if not user_id or not role:
        return redirect('login')
    try:
        appointment = Appointment.objects.get(pk=appointment_id)
        if (role == 'doctor' and appointment.doctor.user.id == user_id) or (role == 'patient' and appointment.patient.user.id == user_id):
            if appointment.status == 'scheduled':
                appointment.status = 'cancelled'
                appointment.save()
                messages.success(request, 'Appointment cancelled.')
            else:
                messages.error(request, 'Cannot cancel this appointment.')
        else:
            messages.error(request, 'You do not have permission to cancel this appointment.')
    except Appointment.DoesNotExist:
        messages.error(request, 'Appointment not found.')
    if role == 'doctor':
        return redirect('doctor_dashboard')
    else:
        return redirect('patient_dashboard')

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comments']


def leave_feedback(request, appointment_id):
    if request.session.get('role') != 'patient':
        return redirect('login')
    patient = Patient.objects.get(user_id=request.session.get('user_id'))
    appointment = Appointment.objects.get(pk=appointment_id, patient=patient)
    doctor = appointment.doctor
    # Only allow feedback for completed appointments and if not already given
    if appointment.status != 'completed' or Feedback.objects.filter(patient=patient, doctor=doctor, date=appointment.date).exists():
        messages.error(request, 'Cannot leave feedback for this appointment.')
        return redirect('patient_dashboard')
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.patient = patient
            feedback.doctor = doctor
            feedback.date = appointment.date
            feedback.save()
            messages.success(request, 'Feedback submitted!')
            return redirect('patient_dashboard')
    else:
        form = FeedbackForm()
    return render(request, 'leave_feedback.html', {'form': form, 'appointment': appointment, 'doctor': doctor})
