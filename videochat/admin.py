from django.contrib import admin
from .models import *  # Import your model here

# Register your model
admin.site.register(Patient)
admin.site.register(Appointment)
admin.site.register(ConsultationRequest)
admin.site.register(Diagnosis)
admin.site.register(Prescription)
admin.site.register(TreatmentPlan)
admin.site.register(DoctorProfile)  





