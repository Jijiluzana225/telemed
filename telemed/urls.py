from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from videochat.views import *

urlpatterns = [
    path("admin/", admin.site.urls),
   
    
    path("success/", patient_success, name="patient_success"),
    path("room/<str:room_name>/", room),

    # path("appointments/", appointment_list, name="appointment_list"),
    # path("appointments/create/", create_appointment, name="create_appointment"),

    path("doctor/consultation/<int:consultation_id>/add-appointment/", add_appointment,name="add_appointment"),
   
    path("logout/", patient_logout, name="patient_logout"),

    path("", patient_login, name="patient_login"),
    path("register/", register_patient, name="register_patient"),
    path("verify-otp/", verify_otp_view, name="verify_otp"),  # ✅ ADD THIS
    path("dashboard/", patient_dashboard, name="patient_dashboard"),
    path("resend-otp/", resend_otp, name="resend_otp"),
    path("request-consultation/",request_consultation,name="request_consultation"),

    path("consultation/<int:consultation_id>/diagnosis/",create_diagnosis,name="create_diagnosis"),
    path("consultation/<int:consultation_id>/prescription/",add_prescription,name="add_prescription"),
    path("consultation/<int:consultation_id>/treatment-plan/",create_treatment_plan,name="create_treatment_plan"),

    path("doctor/register/",doctor_register,name="doctor_register"),
    path("doctor/login/", doctor_login, name="doctor_login"),
    path("doctor/dashboard/", doctor_dashboard, name="doctor_dashboard"),
    path("doctor/logout/", doctor_logout, name="doctor_logout"),
    path("doctor/consultation/<int:pk>/", process_consultation,name="process_consultation"),
    
    path("patient/profile/edit/", patient_profile_update, name="patient_profile_update")
    


]

# ✅ MEDIA FILES (profile pictures)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)