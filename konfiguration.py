"""
Konfigurationsmodul für den Asset Tracker Bot.
Lädt Umgebungsvariablen und richtet Logging ein.
"""
import os
import logging
from dotenv import load_dotenv

# Lade Umgebungsvariablen aus .env-Datei
load_dotenv()

# Einstellungen
BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "asset_tracker")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORT = os.getenv("DB_PASSWORT", "mysecretpassword")

# Datenbank-Verbindungsstring
DATENBANK_URL = f"postgresql://{DB_USER}:{DB_PASSWORT}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Logging-Konfiguration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)