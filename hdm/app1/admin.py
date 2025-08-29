from django.contrib import admin
from .models import (User,Patient,Doctor,Appointment,Availability,Prescription,ConsultationNote,Feedback,Salary,Expense,Billing)
# Register your models here.
admin.site.register(User)
admin.site.register(Patient)
admin.site.register(Doctor)
admin.site.register(Appointment)
admin.site.register(Availability)
admin.site.register(Prescription)
admin.site.register(ConsultationNote)
admin.site.register(Feedback)
admin.site.register(Salary)
admin.site.register(Expense)
admin.site.register(Billing)