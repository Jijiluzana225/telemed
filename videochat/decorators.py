from django.shortcuts import redirect

def patient_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.session.get("patient_id"):
            return redirect("patient_login")
        return view_func(request, *args, **kwargs)
    return wrapper