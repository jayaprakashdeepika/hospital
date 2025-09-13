from django import forms
from .models import Patient , Appointment , Prescription,Bill

class PatientForm(forms.ModelForm):
    
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = Patient
        fields = ["name", "age", "gender", "email", "phone", "address", "medical_history"]

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["patient", "doctor", "date", "time", "reason"]
class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ["patient", "medication", "notes"]
class PaymentForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ["insurance_info"]
class TreatmentPlanForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ["treatment_plan"]