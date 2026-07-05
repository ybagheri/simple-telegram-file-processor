import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.absolute()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = int(os.getenv("GROUP_ID"))
SESSION_NAME = os.getenv("SESSION_NAME", "userbot")

PROJECT_IDENTIFIER = "IELTS"
PROTOCOL_VERSION = 1

PATHS = {
    "downloads": BASE_DIR / "downloads",
    "outputs": BASE_DIR / "outputs",
    "logs": BASE_DIR / "logs",
    "logo": BASE_DIR / "logo",
    "sessions": BASE_DIR / "sessions",
}

JOB_FOLDERS = ["input", "extracted", "output", "temp", "thumbs"]

for path in PATHS.values():
    path.mkdir(parents=True, exist_ok=True)

SESSION_PATH = PATHS["sessions"] / SESSION_NAME
