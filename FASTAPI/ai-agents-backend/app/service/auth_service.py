import json
from pathlib import Path
from app.core.security import hash_password, verify_password
import random
import time
import smtplib
from email.message import EmailMessage
import os
from app.service.otp_store import save_otp, verify_otp as verify_mobile_otp_store


DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "mock_candidate_payload.json"

from dotenv import load_dotenv
load_dotenv()

otp_store = {}
OTP_EXPIRY = 300

def generate_otp():
    return str(random.randint(100000, 999999))

def send_otp(email: str):
    otp = generate_otp()

    otp_store[email] = {
        "otp": otp,
        "expires_at": time.time() + OTP_EXPIRY
    }

    msg = EmailMessage()
    msg["Subject"] = "Your Login OTP"
    msg["From"] = os.getenv("SMTP_EMAIL")
    msg["To"] = email
    msg.set_content(f"Your OTP is: {otp}")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(
            os.getenv("SMTP_EMAIL"),
            os.getenv("SMTP_PASSWORD")
        )
        server.send_message(msg)

def verify_otp(email: str, otp: str) -> bool:
    data = otp_store.get(email)

    if not data:
        return False

    if time.time() > data["expires_at"]:
        del otp_store[email]
        return False

    if data["otp"] != otp:
        return False

    del otp_store[email]
    return True

def send_mobile_otp(mobile: str):
    otp = generate_otp()
    save_otp(mobile, otp)
    print(f" Mobile OTP for {mobile}: {otp}")  # Demo ke liye
    return True

def verify_mobile_otp(mobile: str, otp: str) -> bool:
    return verify_mobile_otp_store(mobile, otp)


def authenticate_user(username: str, password: str):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    user = data["candidate_details"]

    if user["email"] != username:
        return False

    # stored_password = hash_password(user["password"])
    return verify_password(password, user["password"])