from django.contrib import admin
from .models import Patient, Doctor, Appointment,Bill,Prescription,HealthResource,Facility

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("name", "age", "gender", "email", "phone")
    search_fields = ("name", "email", "phone")
    list_filter = ("gender",)

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("name", "specialization", "email", "phone")
    search_fields = ("name", "specialization", "email")

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "date", "time", "reason")
    list_filter = ("date", "doctor")
    search_fields = ("patient__name", "doctor__name", "reason")
admin.site.register(Bill)

admin.site.register(Prescription)
admin.site.register(HealthResource)
admin.site.register(Facility)