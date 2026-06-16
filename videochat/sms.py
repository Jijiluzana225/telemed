import requests
from django.conf import settings

def send_otp(number, otp):

    endpoint = "https://api.itexmo.com/api/broadcast"
    number = "0977043781"

    payload = {
        "Email": "didi.luzana@gmail.com",
        "Password": "Viza0225!",
        "ApiCode": settings.ITEXMO_API_CODE,
        "Recipients": number,
        "Message": f"Your OTP is {otp}"
    }

    response = requests.post(endpoint, json=payload)

    print(response.text)

    return response.text




import requests
from django.conf import settings

def send_otp(number, otp):

    url = "https://api.itexmo.com/api/broadcast"

    payload = {
        "Email": "didi.luzana@gmail.com",
        "Password": "Viza0225!",
        "ApiCode": settings.ITEXMO_API_CODE,
        "Recipients": ["09946415467"],  # IMPORTANT: list format
        "Message": f"Your OTP is {otp}",
        "SenderId": "ITEXMO SMS"
    }

    response = requests.post(url, json=payload)

    print("STATUS:", response.status_code, flush=True)
    print("RESPONSE:", response.text, flush=True)

    return response.text


