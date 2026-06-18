import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")
MEDIA_PATH = os.getenv("MEDIA_PATH", "/app/media")
MAX_PHOTOS = int(os.getenv("MAX_PHOTOS", 10))
SECRET_KEY = os.getenv("SECRET_KEY")

# Ensure dirs
os.makedirs(MEDIA_PATH, exist_ok=True)
os.makedirs(os.path.join(MEDIA_PATH, "photos"), exist_ok=True)
os.makedirs(os.path.join(MEDIA_PATH, "videos"), exist_ok=True)
