from django import forms
from django.core.exceptions import ValidationError
from .models import Patient
import re


class PatientForm(forms.ModelForm):

    class Meta:
        model = Patient
        fields = "__all__"

        widgets = {
            "first_name": forms.TextInput(attrs={
                "class": "form-control",
                "autofocus": "autofocus"
            }),

            "last_name": forms.TextInput(attrs={
                "class": "form-control"
            }),

            "middle_name": forms.TextInput(attrs={
                "class": "form-control"
            }),

            "date_of_birth": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),

            "age": forms.NumberInput(attrs={
                "class": "form-control"
            }),

            "gender": forms.Select(attrs={
                "class": "form-select"
            }),

            "phone_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "09171234567"
            }),

            "email": forms.EmailInput(attrs={
                "class": "form-control"
            }),

            "address": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2
            }),

            "emergency_contact_name": forms.TextInput(attrs={
                "class": "form-control"
            }),

            "emergency_contact_number": forms.TextInput(attrs={
                "class": "form-control"
            }),

            "emergency_relationship": forms.TextInput(attrs={
                "class": "form-control"
            }),

            "blood_type": forms.Select(attrs={
                "class": "form-select"
            }),

            "allergies": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2
            }),

            "existing_conditions": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2
            }),

            "current_medications": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2
            }),

            "profile_picture": forms.ClearableFileInput(attrs={
                "class": "form-control"
            }),
        }

    # ==============================
    # 🔥 PHONE VALIDATION + DUPLICATE CHECK
    # ==============================
    def clean_phone_number(self):
        phone = self.cleaned_data.get("phone_number")

        if not phone:
            raise ValidationError("Phone number is required.")

        # remove all non digits
        phone = re.sub(r"\D", "", phone)

        # ensure PH format (11 digits, starts with 09)
        if not re.match(r"^09\d{9}$", phone):
            raise ValidationError("Enter a valid PH number (09171234567).")

        # 🚨 DUPLICATE CHECK
        if Patient.objects.filter(phone_number=phone).exists():
            raise ValidationError("This phone number " + phone + " is already registered.")

        return phone

    # ==============================
    # 🔥 REQUIRED FIELD VALIDATION (custom messages)
    # ==============================
    def clean_first_name(self):
        data = self.cleaned_data.get("first_name")
        if not data:
            raise ValidationError("First name is required.")
        return data

    def clean_last_name(self):
        data = self.cleaned_data.get("last_name")
        if not data:
            raise ValidationError("Last name is required.")
        return data

    def clean_date_of_birth(self):
        data = self.cleaned_data.get("date_of_birth")
        if not data:
            raise ValidationError("Date of birth is required.")
        return data

    def clean_gender(self):
        data = self.cleaned_data.get("gender")
        if not data:
            raise ValidationError("Gender is required.")
        return data

    def clean_address(self):
        data = self.cleaned_data.get("address")
        if not data:
            raise ValidationError("Address is required.")
        return data

from django import forms
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = "__all__"

        widgets = {
            "patient": forms.Select(attrs={
                "class": "form-select"
            }),

            "appointment_date": forms.DateInput(
                attrs={
                    "class": "form-control",
                    "type": "date"
                }
            ),

            "appointment_time": forms.TimeInput(
                attrs={
                    "class": "form-control",
                    "type": "time"
                }
            ),

            "room_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Example: Viza0225"
                }
            ),

            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Optional consultation notes..."
                }
            ),
        }



from django import forms

class PatientLoginForm(forms.Form):
    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "First Name"
        })
    )

    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Last Name"
        })
    )

    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            "class": "form-control",
            "type": "date"
        })
    )



    from django import forms

class OTPForm(forms.Form):
    otp = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter OTP"
        })
    )


    from django import forms
from .models import ConsultationRequest


class ConsultationRequestForm(forms.ModelForm):
    class Meta:
        model = ConsultationRequest
        fields = ["chief_complaint", "symptoms"]

        widgets = {
            "chief_complaint": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3
            }),
            "symptoms": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4
            }),
        }



from django import forms
from .models import Diagnosis, Prescription, TreatmentPlan


class DiagnosisForm(forms.ModelForm):
    class Meta:
        model = Diagnosis
        fields = ["diagnosis_text", "doctor_notes"]

        widgets = {
            "diagnosis_text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4
            }),
            "doctor_notes": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4
            }),
        }


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = [
            "prescription",
            "prescription_attachment"
        ]

        widgets = {
           
        }


class TreatmentPlanForm(forms.ModelForm):
    class Meta:
        model = TreatmentPlan
        fields = ["instructions", "follow_up_date"]

        widgets = {
            "instructions": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4
            }),
            "follow_up_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),
        }


from django import forms
from django.contrib.auth.models import User
from .models import DoctorProfile


class DoctorRegistrationForm(forms.ModelForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    class Meta:
        model = DoctorProfile
        fields = [
            "first_name",
            "last_name",
            "specialization",
            "license_number",
            "phone_number",
            "email",
            "clinic_address",
            "profile_picture",
        ]

        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "specialization": forms.TextInput(attrs={"class": "form-control"}),
            "license_number": forms.TextInput(attrs={"class": "form-control"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "clinic_address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "profile_picture": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_username(self):
        username = self.cleaned_data["username"]

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists.")

        return username

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm = cleaned_data.get("confirm_password")

        if password != confirm:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data
    

    from django import forms
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["appointment_date", "room_name", "notes", "status"]
        widgets = {
            "appointment_date": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"}
            ),
            "room_name": forms.TextInput(
    attrs={
        "class": "form-control",
        "value": "E-Doc-225",
        "readonly": "readonly"
    }
),
            "notes": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "status": forms.Select(
                attrs={"class": "form-select"}
            ),
        }



# forms.py
from django import forms
from .models import ConsultationRequest

class ConsultationStatusForm(forms.ModelForm):
    class Meta:
        model = ConsultationRequest
        fields = ["status"]
        widgets = {
            "status": forms.Select(attrs={"class": "form-select"})
        }


from django import forms
from .models import Patient

class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            "first_name",
            "last_name",
            "middle_name",
            "phone_number",
            "email",
            "address",
            "profile_picture",
        ]

        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "middle_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "profile_picture": forms.FileInput(attrs={"class": "form-control"}),
        }