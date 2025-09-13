from django.urls import path
from . import views

urlpatterns = [
    # Home
    path("", views.home, name="home"),

    # Patient
    path("register/", views.register_patient, name="register_patient"),
    path("book/", views.book_appointment, name="book_appointment"),
    path("patient/login/", views.patient_login, name="patient_login"),
    path("patient/dashboard/", views.patient_dashboard, name="patient_dashboard"),
    path("patient/update_history/", views.update_medical_history, name="update_medical_history"),

    # Appointments
    path("appointments/", views.view_appointments, name="view_appointments"),
    path("appointments/edit/<int:pk>/", views.edit_appointment, name="edit_appointment"),
    path("appointments/cancel/<int:pk>/", views.cancel_appointment, name="cancel_appointment"),

    # Billing
    path("billing/", views.billing_and_payments, name="billing_and_payments"),
    path("billing/pay/<int:bill_id>/", views.pay_bill, name="pay_bill"),
    path("payment_success/", views.payment_success, name="payment_success"),  # use query param ?session_id=

    # Doctor
    path("doctor/dashboard/", views.doctor_dashboard, name="doctor_dashboard"),
    path("doctor/prescribe/", views.add_prescription, name="add_prescription"),
    path("doctor/patients/", views.patient_list, name="patient_list"),
    path("doctor/patient/<int:patient_id>/", views.patient_detail, name="patient_detail"),
    path("doctor/patient/<int:patient_id>/treatment/", views.update_treatment_plan, name="update_treatment_plan"),

    path("doctor/login/", views.doctor_login, name="doctor_login"),

    # Resources
    path("resources/", views.health_resources, name="health_resources"),

    # Admin
    path("admin/users/", views.user_management, name="user_management"),
    path("admin/facilities/", views.facility_management, name="facility_management"),

    # Bills by email search
    path("bills/", views.view_bills, name="view_bills"),
]
