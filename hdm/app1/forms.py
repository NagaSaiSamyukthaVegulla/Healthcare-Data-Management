from django import forms
from .models import User, Doctor, Patient

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=User.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role']


class DoctorRegistrationForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['specialization', 'contact', 'email']


class PatientRegistrationForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['dob', 'gender', 'contact', 'address']


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
