import os
from pathlib import Path
from dotenv import load_dotenv
from authlib.integrations.starlette_client import OAuth

# Load .env here (IMPORTANT)
# BASE_DIR = Path(__file__).resolve().parent.parent
# load_dotenv(BASE_DIR / ".env")

oauth = OAuth()

oauth.register(
    name="google",
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID"),
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)
