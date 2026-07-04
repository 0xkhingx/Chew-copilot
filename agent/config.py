import os
from pathlib import Path
from dotenv import load_dotenv

dotenv_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=dotenv_path)

BTL_API_KEY = os.environ.get("BTL_API_KEY")
BTL_BASE_URL = os.environ.get(
    "BTL_BASE_URL", "https://api.badtheorylabs.com/v1"
)
BTL_MODEL = os.environ.get("BTL_MODEL", "btl-2")
