from datetime import datetime, timedelta

otp_db = {}

def save_otp(key: str, otp: str):
    otp_db[key] = {
        "otp": otp,
        "expires": datetime.utcnow() + timedelta(minutes=5)
    }

def verify_otp(key: str, otp: str) -> bool:
    data = otp_db.get(key)
    if not data:
        return False
    if data["expires"] < datetime.utcnow():
        return False
    return data["otp"] == otp
 