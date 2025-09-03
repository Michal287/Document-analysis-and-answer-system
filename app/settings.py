import os
from pathlib import Path
from dotenv import load_dotenv

# Wczytaj zmienne z .env
load_dotenv()

# Ścieżki
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

# Token HF (lub None jeśli nie ustawiony)
HF_TOKEN = os.getenv("HUGGINGFACE_TOKEN")