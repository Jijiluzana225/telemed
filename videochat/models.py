from django.db import models
from cloudinary_storage.storage import MediaCloudinaryStorage


class Patient(models.Model):
    # 👤 Basic Identity
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)

    # 📌 Personal Info
    date_of_birth = models.DateField()
    age = models.PositiveIntegerField(blank=True, null=True)
    gender = models.CharField(
        max_length=10,
        choices=[
            ("Male", "Male"),
            ("Female", "Female"),
            ("Other", "Other"),
        ]
    )

    # 📞 Contact Info
    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField()

    # 🆔 Emergency Contact
    emergency_contact_name = models.CharField(max_length=150)
    emergency_contact_number = models.CharField(max_length=20)
    emergency_relationship = models.CharField(max_length=50)

    # 🏥 Medical Info (basic)
    blood_type = models.CharField(
        max_length=5,
        blank=True,
        null=True,
        choices=[
            ("A+", "A+"),
            ("A-", "A-"),
            ("B+", "B+"),
            ("B-", "B-"),
            ("AB+", "AB+"),
            ("AB-", "AB-"),
            ("O+", "O+"),
            ("O-", "O-"),
        ]
    )

    allergies = models.TextField(blank=True, null=True)
    existing_conditions = models.TextField(blank=True, null=True)
    current_medications = models.TextField(blank=True, null=True)

    # 🖼️ Profile Picture
    profile_picture = models.ImageField(storage=MediaCloudinaryStorage(), upload_to='telemed/', blank=False, null=False)
        
    

    # 📅 Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.last_name}, {self.first_name}"
    

from django.db import models

class Appointment(models.Model):
    consultation = models.OneToOneField(
        "ConsultationRequest",
        on_delete=models.CASCADE,
        related_name="appointment",
        null=True,
        blank=True
    )

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE,related_name="appointments")
    room_name = models.CharField(max_length=100)
    appointment_date = models.DateTimeField()
    notes = models.TextField(blank=True)

    STATUS_CHOICES = [
        ("scheduled", "Scheduled"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="scheduled")
        

from django.db import models


class ConsultationRequest(models.Model):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="consultations"
    )

    chief_complaint = models.TextField()
    symptoms = models.TextField()
    consultation_date = models.DateTimeField(auto_now_add=True)

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("ongoing", "Ongoing"),
        ("completed", "Completed"),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    def __str__(self):
        return f"Consultation #{self.id} - {self.patient.first_name}"


class Diagnosis(models.Model):
    consultation = models.OneToOneField(
        ConsultationRequest,
        on_delete=models.CASCADE,
        related_name="diagnosis"
    )

    diagnosis_text = models.TextField()
    doctor_notes = models.TextField(blank=True, null=True)
    diagnosed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Diagnosis for Consultation {self.consultation.id}"


class Prescription(models.Model):
    consultation = models.ForeignKey(
        ConsultationRequest,
        on_delete=models.CASCADE,
        related_name="prescriptions"
    )

    prescription = models.TextField(max_length=255)
    prescription_attachment =  models.ImageField(storage=MediaCloudinaryStorage(), upload_to='telemed/', blank=True, null=True)

    def __str__(self):
        return f"{self.prescription} - Consultation {self.consultation.id}"


class TreatmentPlan(models.Model):
    consultation = models.ForeignKey(
        ConsultationRequest,
        on_delete=models.CASCADE,
        related_name="treatment_plans"
    )

    instructions = models.TextField()
    follow_up_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"Treatment Plan - Consultation {self.consultation.id}"
    


from django.db import models
from django.contrib.auth.models import User


class DoctorProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="doctor_profile"
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=150)
    license_number = models.CharField(max_length=100, unique=True)

    phone_number = models.CharField(max_length=20)
    email = models.EmailField(unique=True)

    clinic_address = models.TextField()

    profile_picture =  models.ImageField(storage=MediaCloudinaryStorage(), upload_to='telemed/', blank=False, null=False)
    

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.first_name} {self.last_name}"