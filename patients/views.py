from django.shortcuts import render, redirect
from .forms import PatientForm , AppointmentForm, Appointment,PrescriptionForm,TreatmentPlanForm
from django.contrib import messages
from .models import Bill,Doctor,Appointment,Patient,HealthResource,Prescription,Facility
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404,render,redirect
from django.contrib.auth import authenticate, login
from decimal import Decimal, InvalidOperation
from django.utils import timezone
from .models import Bill
from .forms import PaymentForm
import stripe
from django.conf import settings
from django.http import JsonResponse
from django.contrib.auth.hashers import make_password,check_password
from django.core.exceptions import PermissionDenied

stripe.api_key = settings.STRIPE_SECRET_KEY


def register_patient(request):
    if request.method == "POST":
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            # Hash password before saving
            patient.password = make_password(request.POST.get("password"))
            patient.save()
            messages.success(request, "Patient registered successfully! Please log in.")
            return redirect("patient_login")
    else:
        form = PatientForm()
    return render(request, "patients/register.html", {"form": form})

def book_appointment(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save()
         # automatically create a bill
            Bill.objects.create(
                patient=appointment.patient,
                appointment=appointment,
                amount=Decimal("500.00"),  # default consultation fee
                status="Pending"
            )
            messages.success(request, "Appointment booked and bill generated!")
            return redirect("billing_and_payments")  # 👈 go to billing
    else:
        form = AppointmentForm()

    return render(request, "patients/book_appointment.html", {"form": form})
def home(request):
    return render(request, "patients/home.html")

def view_appointments(request):
    patient_id = request.session.get("patient_id")
    if not patient_id:
        messages.error(request, "You must be logged in as a patient to view appointments.")
        return redirect("patient_login")

    appointments = Appointment.objects.filter(patient_id=patient_id)
    return render(request, "patients/view_appointments.html", {"appointments": appointments})

def view_bills(request):
    bills = None
    if request.method == "POST":
        email = request.POST.get("email")
        bills = Bill.objects.filter(patient__email=email)
    return render(request, "patients/view_bills.html", {"bills": bills})

@login_required(login_url="/patients/doctor/login/")
def doctor_dashboard(request):
    try:
        doctor = Doctor.objects.get(user=request.user)  # find doctor linked to logged-in user
    except Doctor.DoesNotExist:
        return redirect("doctor_login")

    appointments = Appointment.objects.filter(doctor=doctor)

    return render(request, "patients/doctor_dashboard.html", {
        "doctor": doctor,
        "appointments": appointments
    })

@login_required
def add_prescription(request):
    patient_id = request.GET.get("patient_id")  # get patient from query string

    if request.method == "POST":
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            # link doctor automatically
            doctor = Doctor.objects.get(user=request.user)
            prescription.doctor = doctor
            prescription.save()
            messages.success(request, "Prescription added successfully!")
            return redirect("doctor_dashboard")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        if patient_id:
            form = PrescriptionForm(initial={"patient": patient_id})
        else:
            form = PrescriptionForm()

    return render(request, "patients/add_prescription.html", {"form": form})

@staff_member_required
def facility_management(request):
    facilities = Facility.objects.all()
    return render(request, "patients/facility_management.html", {"facilities": facilities})

@staff_member_required
def user_management(request):
    users = User.objects.all()
    return render(request, "patients/user_management.html", {"users": users})

@login_required
def patient_list(request):
    doctor = Doctor.objects.filter(user=request.user).first()
    appointments = Appointment.objects.filter(doctor=doctor)
    patients = [appt.patient for appt in appointments]
    return render(request, "patients/patient_list.html", {"patients": patients})

@login_required
def patient_detail(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)
    return render(request, "patients/patient_detail.html", {"patient": patient})

def home(request):
    return render(request, "patients/home.html")

def health_resources(request):
    resources = HealthResource.objects.all()
    return render(request, "patients/health_resources.html", {"resources": resources})

def doctor_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user is not None:
            try:
                doctor = Doctor.objects.get(user=user)  # ensure user is a doctor
                login(request, user)
                return redirect("doctor_dashboard")
            except Doctor.DoesNotExist:
                messages.error(request, "You are not authorized as a doctor.")
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, "patients/doctor_login.html")

def edit_appointment(request, pk):
    try:
        appointment = Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
        messages.error(request, "This appointment no longer exists.")
        return redirect("view_appointments")

    # proceed with edit logic
    if request.method == "POST":
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, "Appointment updated successfully.")
            return redirect("view_appointments")
    else:
        form = AppointmentForm(instance=appointment)

    return render(request, "patients/edit_appointment.html", {"form": form})
@login_required(login_url="/patients/doctor/login/")
def cancel_appointment(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    # ✅ Only allow doctors to cancel
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        raise PermissionDenied("Only doctors can cancel appointments.")

    # ✅ Ensure this doctor is assigned to this appointment
    if appointment.doctor != doctor:
        raise PermissionDenied("You are not authorized to cancel this appointment.")

    appointment.delete()
    messages.success(request, "Appointment canceled successfully.")
    return redirect("view_appointments")

def billing_and_payments(request):
    fixed_bills = []
    for bill in Bill.objects.all():
        try:
            bill.amount = Decimal(bill.amount)
        except (InvalidOperation, TypeError, ValueError):
            bill.amount = Decimal("0.00")
            bill.save()
        fixed_bills.append(bill)

    return render(request, "patients/billing.html", {
        "bills": fixed_bills,
        "STRIPE_PUBLISHABLE_KEY": settings.STRIPE_PUBLISHABLE_KEY
    })

@login_required
def pay_bill(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id)

    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price_data": {
                    "currency": "inr",  # ✅ Change to INR
                    "product_data": {"name": f"Bill #{bill.id}"},
                    "unit_amount": int(float(bill.amount) * 100),  # ✅ convert rupees to paise
                },
                "quantity": 1,
            }],
            mode="payment",
            success_url="http://127.0.0.1:8000/patients/payment_success/?session_id={CHECKOUT_SESSION_ID}",
            cancel_url="http://127.0.0.1:8000/patients/billing/",
            metadata={"bill_id": str(bill.id)},
        )

        return redirect(checkout_session.url, code=303)

    except Exception as e:
        messages.error(request, f"Error creating Stripe checkout: {str(e)}")
        return redirect("billing_and_payments")

def payment_success(request):
    session_id = request.GET.get("session_id")
    if not session_id:
        messages.error(request, "Session ID missing")
        return redirect("billing_and_payments")

    session = stripe.checkout.Session.retrieve(session_id)
    bill_id = session.metadata.get("bill_id")  # use metadata
    bill = Bill.objects.get(id=bill_id)
    bill.status = "Paid"
    bill.save()
    return render(request, "patients/payment_success.html", {"bill": bill})

@login_required
def update_treatment_plan(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)

    if request.method == "POST":
        form = TreatmentPlanForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, "Treatment plan updated successfully!")
            return redirect("patient_detail", patient_id=patient.id)
    else:
        form = TreatmentPlanForm(instance=patient)

    return render(request, "patients/update_treatment_plan.html", {
        "form": form,
        "patient": patient
    })

def patient_login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            patient = Patient.objects.get(email=email)
            if check_password(password, patient.password):
                request.session["patient_id"] = patient.id  # ✅ store in session
                messages.success(request, f"Welcome {patient.name}!")
                return redirect("patient_dashboard")  # 👈 redirect to dashboard
            else:
                messages.error(request, "Invalid password.")
        except Patient.DoesNotExist:
            messages.error(request, "No patient with this email.")
    return render(request, "patients/patient_login.html")

@login_required
def patient_dashboard(request):
    # Get patient from session (not request.user)
    patient_id = request.session.get("patient_id")
    if not patient_id:
        messages.error(request, "You must log in first.")
        return redirect("patient_login")

    # Fetch the patient from database
    patient = get_object_or_404(Patient, id=patient_id)

    # Get patient-specific data
    appointments = Appointment.objects.filter(patient=patient)
    bills = Bill.objects.filter(patient=patient)

    return render(request, "patients/patient_dashboard.html", {
        "patient": patient,
        "appointments": appointments,
        "bills": bills,
    })

@login_required
def update_medical_history(request):
    # Get patient ID from session
    patient_id = request.session.get("patient_id")
    if not patient_id:
        messages.error(request, "You must log in first.")
        return redirect("patient_login")

    patient = get_object_or_404(Patient, id=patient_id)

    if request.method == "POST":
        medical_history = request.POST.get("medical_history")
        patient.medical_history = medical_history
        patient.save()
        messages.success(request, "Medical history updated successfully.")
        return redirect("patient_dashboard")

    return render(request, "patients/update_medical_history.html", {"patient": patient})