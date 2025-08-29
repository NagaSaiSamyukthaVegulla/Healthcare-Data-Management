from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboards (placeholders for now)
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('doctor_dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('patient_dashboard/', views.patient_dashboard, name='patient_dashboard'),

    path('doctor/availability/', views.doctor_availability, name='doctor_availability'),
    path('patient/book/', views.book_appointment, name='book_appointment'),
    path('doctor/appointment/<int:appointment_id>/add_prescription_note/', views.add_prescription_note, name='add_prescription_note'),
    path('doctor/appointment/<int:appointment_id>/complete/', views.mark_appointment_completed, name='mark_appointment_completed'),
    path('appointment/<int:appointment_id>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('appointment/<int:appointment_id>/feedback/', views.leave_feedback, name='leave_feedback'),
]
