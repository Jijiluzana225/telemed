from .decorators import patient_login_required
from django.contrib.auth.decorators import login_required
from zoneinfo import ZoneInfo
from django.utils import timezone

from unittest import result

from urllib3 import request

from .sms import send_otp


from django.shortcuts import render

def room(request, room_name):
    return render(request, "room.html", {
        "room_name": room_name
    })

@patient_login_required
def patient_landing(request):
    return render(request, "patient_landing.html")
from django.shortcuts import render, redirect
from .forms import PatientForm

def register_patient(request):

    if request.method == "POST":

        form = PatientForm(request.POST, request.FILES)

        if form.is_valid():
            patient = form.save()

            request.session["patient_id"] = patient.id

            return redirect("patient_dashboard")

        # ❗ IMPORTANT: return form WITH errors
        return render(request, "patient_register.html", {
            "form": form
        })

    else:

        initial = {
            "first_name": request.session.get("pending_first_name"),
            "last_name": request.session.get("pending_last_name"),
            "date_of_birth": request.session.get("pending_dob"),
        }

        form = PatientForm(initial=initial)

    return render(request, "patient_register.html", {
        "form": form
    })

def patient_success(request):
    return render(request, "patient_success.html")


from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from datetime import datetime
from .models import Appointment
from .forms import AppointmentForm

@login_required
# DOCTOR CREATES APPOINTMENT
def create_appointment(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("appointment_list")
    else:
        form = AppointmentForm()

    return render(request, "create_appointment.html", {"form": form})



from django.utils import timezone
from datetime import datetime

@login_required
def appointment_list(request):
    appointments = Appointment.objects.select_related("patient")

    for appt in appointments:

        appointment_datetime = timezone.make_aware(
            datetime.combine(
                appt.appointment_date,
                appt.appointment_time
            )
        )

        appt.is_active = timezone.now() >= appointment_datetime

    return render(
        request,
        "appointment_list.html",
        {"appointments": appointments}
    )

from django.shortcuts import render, redirect
from .forms import PatientLoginForm
from .models import Patient
from .utils import send_sms
import random


def patient_login(request):

    if request.method == "POST":

        form = PatientLoginForm(request.POST)

        if form.is_valid():

            first_name = form.cleaned_data["first_name"]
            last_name = form.cleaned_data["last_name"]
            dob = form.cleaned_data["date_of_birth"]

            try:
                # 👤 FIND PATIENT
                patient = Patient.objects.get(
                    first_name=first_name,
                    last_name=last_name,
                    date_of_birth=dob
                )

                # 🔐 GENERATE OTP
                otp = random.randint(100000, 999999)

                # 📱 SMS MESSAGE
                message = f"Dr. Caday Clinic OTP: {otp}. Valid 5 mins. Do not share."

                result = send_sms(patient.phone_number, message)

                print("SMS Result:", result)

                # ❌ CHECK ERROR RESPONSE
                if isinstance(result, dict) and ("error" in result or "errors" in result):
                    return render(request, "patient_login.html", {
                        "form": form,
                        "error": "Failed to send OTP. Please try again."
                    })

                # 💾 STORE SESSION (FIXED - NO COMMAS)
                request.session["otp_code"] = str(otp)
                request.session["patient_id"] = patient.id
                request.session["patient_first_name"] = patient.first_name
                request.session["patient_last_name"] = patient.last_name

                # ➡️ REDIRECT OTP PAGE
                return redirect("verify_otp")

            except Patient.DoesNotExist:
                return redirect("register_patient")

    else:
        form = PatientLoginForm()

    return render(request, "patient_login.html", {
        "form": form
    })


from django.shortcuts import render, redirect, get_object_or_404
from .models import Patient
from .decorators import patient_login_required


@patient_login_required
def patient_dashboard(request):

    if not request.session.get("patient_id"):
        return redirect("login")

    patient_id = request.session.get("patient_id")
    patient = get_object_or_404(Patient, id=patient_id)

    appointments = patient.appointments.all().order_by("-appointment_date")

    consultations = patient.consultations.all().order_by("-consultation_date")  # ✅ ADD THIS

    return render(request, "patient_dashboard.html", {
        "patient": patient,
        "appointments": appointments,
        "consultations": consultations
    })

def patient_logout(request):
    request.session.flush()
    return redirect("patient_login")


from django.shortcuts import render, redirect
from .forms import OTPForm


def verify_otp(request):

    patient_id = request.session.get("patient_id")

    if not patient_id:
        return redirect("patient_login")

    if request.method == "POST":

        form = OTPForm(request.POST)

        if form.is_valid():

            entered_otp = form.cleaned_data["otp"]
            saved_otp = request.session.get("otp")

            if entered_otp == saved_otp:

                # Mark as logged in
                request.session["verified"] = True

                return redirect("patient_dashboard")

            else:
                form.add_error("otp", "Invalid OTP")

    else:
        form = OTPForm()

    return render(
        request,
        "verify_otp.html",
        {"form": form}
    )



from django.shortcuts import render, redirect
from .models import Patient

def verify_otp_view(request):
    if request.method == "POST":
        user_otp = request.POST.get("pin")
        session_otp = request.session.get("otp_code")

        print("USER OTP:", user_otp)
        print("SESSION OTP:", session_otp)

        if not session_otp:
            return render(request, "verify_otp.html", {
                "error": "Session expired. Please login again."
            })

        if str(user_otp).strip() == str(session_otp).strip():

            # ✅ GET PATIENT FROM SESSION (NOT VARIABLE)
            patient_id = request.session.get("patient_id")

            patient = Patient.objects.get(id=patient_id)

            # ✅ LOGIN SESSION FLAGS
            request.session["is_logged_in"] = True

            # cleanup
            request.session.pop("otp_code", None)

            return redirect("patient_dashboard")

        return render(request, "verify_otp.html", {
            "error": "Invalid OTP"
        })

    return render(request, "verify_otp.html")


import random
from django.shortcuts import redirect, render
from .utils import send_sms
from .models import Patient


def resend_otp(request):
    if not request.session.get("patient_id"):
        return redirect("login")

    patient_id = request.session.get("patient_id")
    patient = Patient.objects.get(id=patient_id)

    otp = random.randint(100000, 999999)

    message = f"Your new OTP code is {otp}. It will expire in 5 minutes."

    result = send_sms(patient.phone_number, message)

    print("Resend OTP:", result)

    request.session["otp_code"] = str(otp)

    return redirect("verify_otp")

from django.shortcuts import render, redirect
from .forms import ConsultationRequestForm
from .models import ConsultationRequest, Patient
from .utils import send_sms


@patient_login_required
def request_consultation(request):

    patient_id = request.session.get("patient_id")

    if not patient_id:
        return redirect("login")

    patient = Patient.objects.get(id=patient_id)

    if request.method == "POST":
        form = ConsultationRequestForm(request.POST)

        if form.is_valid():
            consultation = form.save(commit=False)
            consultation.patient = patient
            consultation.save()

            # 📱 CLEAN SMS MESSAGE (NO LINKS, NO INVALID TEXT)
            message = (
    f"Dr Caday Clinic: Consultation #{consultation.id} received.\n"
    f"Patient: {patient.first_name} {patient.last_name}.\n"
    f"Age: {patient.age}.\n"
    f"Address: {patient.address}.\n \n"
    f"Complaint: {consultation.chief_complaint}." 

)

            # 📤 SEND SMS TO PATIENT (NOT HARD-CODED NUMBER)
            result = send_sms("09177043781", message)

            print("SMS Result:", result)

            # ❌ OPTIONAL ERROR CHECK
            if isinstance(result, dict) and ("error" in result or "errors" in result):
                print("SMS failed for consultation notification")

            return redirect("patient_dashboard")

    else:
        form = ConsultationRequestForm()

    return render(request, "request_consultation.html", {
        "form": form
    })


from django.shortcuts import render, redirect, get_object_or_404
from .models import ConsultationRequest, Diagnosis
from .forms import DiagnosisForm

@login_required
def create_diagnosis(request, consultation_id):
    consultation = get_object_or_404(
        ConsultationRequest,
        id=consultation_id
    )

    diagnosis = Diagnosis.objects.filter(
        consultation=consultation
    ).first()

    if request.method == "POST":
        form = DiagnosisForm(
            request.POST,
            instance=diagnosis
        )

        if form.is_valid():
            obj = form.save(commit=False)
            obj.consultation = consultation
            obj.save()

            return redirect(
                "process_consultation",
                consultation.id
            )

    else:
        form = DiagnosisForm(instance=diagnosis)

    return render(request, "create_diagnosis.html", {
        "form": form,
        "consultation": consultation
    })

from django.shortcuts import render, redirect, get_object_or_404
from .models import ConsultationRequest, Prescription
from .forms import PrescriptionForm

@login_required
def add_prescription(request, consultation_id):
    consultation = get_object_or_404(
        ConsultationRequest,
        id=consultation_id
    )

    prescription = Prescription.objects.filter(
        consultation=consultation
    ).first()

    if request.method == "POST":
        form = PrescriptionForm(
            request.POST,
            request.FILES,  # ✅ IMPORTANT FIX
            instance=prescription
        )

        if form.is_valid():
            obj = form.save(commit=False)
            obj.consultation = consultation
            obj.save()

            return redirect("process_consultation", consultation.id)

    else:
        form = PrescriptionForm(instance=prescription)

    return render(request, "add_prescription.html", {
        "form": form,
        "consultation": consultation,
        "prescription": prescription
    })

from django.shortcuts import render, redirect, get_object_or_404
from .models import ConsultationRequest, TreatmentPlan
from .forms import TreatmentPlanForm


@login_required 
def create_treatment_plan(request, consultation_id):
    consultation = get_object_or_404(
        ConsultationRequest,
        id=consultation_id
    )

    treatment = TreatmentPlan.objects.filter(
        consultation=consultation
    ).first()

    if request.method == "POST":
        form = TreatmentPlanForm(
            request.POST,
            instance=treatment
        )

        if form.is_valid():
            obj = form.save(commit=False)
            obj.consultation = consultation
            obj.save()

            return redirect(
                "process_consultation",
                consultation.id
            )

    else:
        form = TreatmentPlanForm(
            instance=treatment
        )

    return render(request, "create_treatment_plan.html", {
        "form": form,
        "consultation": consultation
    })

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .forms import DoctorRegistrationForm


def doctor_register(request):
    if request.method == "POST":
        form = DoctorRegistrationForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]

            user = User.objects.create_user(
                username=username,
                password=password
            )

            doctor = form.save(commit=False)
            doctor.user = user
            doctor.save()

            return redirect("doctor_login")

    else:
        form = DoctorRegistrationForm()

    return render(request, "doctor_register.html", {
        "form": form
    })


from django.contrib.auth import authenticate, login


def doctor_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("doctor_dashboard")

        return render(request, "doctor_login.html", {
            "error": "Invalid username or password"
        })

    return render(request, "doctor_login.html")



from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import DoctorProfile


def doctor_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            # check if doctor profile exists
            if DoctorProfile.objects.filter(user=user).exists():
                login(request, user)

                messages.success(request, "Login successful.")
                return redirect("doctor_dashboard")

            else:
                messages.error(request, "This account is not registered as a doctor.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "doctor_login.html")
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import DoctorProfile, ConsultationRequest


@login_required
def doctor_dashboard(request):

    doctor = get_object_or_404(DoctorProfile, user=request.user)

    # 🔵 Pending consultations
    pending_consultations = ConsultationRequest.objects.filter(
        status="pending"
    ).order_by("-consultation_date")

    # 🟢 All other consultations
    other_consultations = ConsultationRequest.objects.exclude(
        status="pending"
    ).order_by("-consultation_date")

    total_pending = pending_consultations.count()

    return render(request, "doctor_dashboard.html", {
        "doctor": doctor,
        "pending_consultations": pending_consultations,
        "other_consultations": other_consultations,
        "total_pending": total_pending,
    })


from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages


def doctor_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("doctor_login")



from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import ConsultationRequest
from .forms import ConsultationStatusForm

@login_required
def process_consultation(request, pk):
    consultation = ConsultationRequest.objects.get(id=pk)

    if request.method == "POST":
        form = ConsultationStatusForm(request.POST, instance=consultation)
        if form.is_valid():
            form.save()
            return redirect("process_consultation", pk=consultation.id)
    else:
        form = ConsultationStatusForm(instance=consultation)

    return render(request, "process_consultation.html", {
        "consultation": consultation,
        "status_form": form
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from zoneinfo import ZoneInfo

from .models import ConsultationRequest, Appointment, Patient
from .forms import AppointmentForm
from .utils import send_sms


@login_required
def add_appointment(request, consultation_id):

    consultation = get_object_or_404(
        ConsultationRequest,
        id=consultation_id
    )

    appointment = Appointment.objects.filter(
        consultation=consultation
    ).first()

    if request.method == "POST":
        form = AppointmentForm(
            request.POST,
            instance=appointment
        )

        if form.is_valid():
            obj = form.save(commit=False)

            obj.consultation = consultation
            obj.patient = consultation.patient

            if not obj.room_name:
                obj.room_name = "E-Doc-225"

            obj.save()

            # Update consultation status
            consultation.status = "ongoing"
            consultation.save()

            # Convert to Manila time
            manila_time = timezone.localtime(
                obj.appointment_date,
                ZoneInfo("Asia/Manila")
            )

            # SMS notification
            message = (
                f"Dr Caday Clinic: Appointment scheduled.\n"
                f"Date: {manila_time.strftime('%Y-%m-%d %I:%M %p')}\n"
                f"Please be ready for your Online Video Consultation."
            )

            result = send_sms(
                consultation.patient.phone_number,
                message
            )

            print("SMS Result:", result)

            if isinstance(result, dict) and (
                "error" in result or "errors" in result
            ):
                print("SMS failed for appointment notification")

            return redirect(
                "process_consultation",
                consultation.id
            )

    else:
        form = AppointmentForm(instance=appointment)

        if not appointment:
            form.fields["room_name"].initial = "E-Doc-225"

    return render(request, "add_appointment.html", {
        "form": form,
        "consultation": consultation,
        "appointment": appointment
    })

from django.shortcuts import render, redirect, get_object_or_404
from .models import Patient
from .forms import PatientProfileForm

@patient_login_required
def patient_profile_update(request):
    patient_id = request.session.get("patient_id")

    if not patient_id:
        return redirect("login")

    patient = get_object_or_404(Patient, id=patient_id)

    if request.method == "POST":
        form = PatientProfileForm(request.POST, request.FILES, instance=patient)
        if form.is_valid():
            form.save()
            return redirect("patient_dashboard")
    else:
        form = PatientProfileForm(instance=patient)

    return render(request, "patient_profile_update.html", {
        "form": form
    })