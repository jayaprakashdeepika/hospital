from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal,InvalidOperation
from django.utils import timezone

class Patient(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    medical_history = models.TextField(blank=True, null=True)  # NEW FIELD
    treatment_plan = models.TextField(blank=True, null=True)
    password = models.CharField(max_length=128, default="")

    def __str__(self):
        return self.name

    
class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)  # link to Django user
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)

    def __str__(self):
        return f"Dr. {self.name} - {self.specialization}"
    
class Appointment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey('Doctor', on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    reason = models.TextField()

    def __str__(self):
        return f"{self.patient.name} - {self.date} {self.time}"

class Bill(models.Model):
    patient = models.ForeignKey("Patient", on_delete=models.CASCADE)
    appointment = models.ForeignKey("Appointment", on_delete=models.CASCADE, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=[("Pending", "Pending"), ("Paid", "Paid")], default="Pending")
    insurance_info = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Bill #{self.id} - {self.patient.name} - {self.status}"

    def clean(self):
        """Auto-fix invalid or empty amounts."""
        try:
            if not self.amount or self.amount == "":
                self.amount = Decimal("500.00")
            else:
                # just test conversion
                self.amount = Decimal(str(self.amount))
        except (InvalidOperation, TypeError, ValueError):
            self.amount = Decimal("500.00")

    def save(self, *args, **kwargs):
        self.clean()  # sanitize before saving
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Bill for {self.patient.name} - {self.amount} ({self.status})"
class Prescription(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)  # required
    medication = models.CharField(max_length=200)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Prescription for {self.patient.name} by Dr. {self.doctor.name}"

class HealthResource(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.title
class Facility(models.Model):
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    location = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} - {self.department} ({self.location})"
