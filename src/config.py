from dotenv import load_dotenv
from pathlib import Path
import os
#env
BASE_DIR = Path(__file__).parent.parent
PATH_TO_ENV = BASE_DIR / ".env"
load_dotenv(PATH_TO_ENV)

PATH_TO_RESOURCES = BASE_DIR / "src" / "resources"

#keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TG_BOT_API_KEY = os.getenv("TG_BOT_API_KEY")

if not OPENAI_API_KEY or not TG_BOT_API_KEY:
    raise ValueError("В .env відсутній OPENAI_API_KEY або TG_BOT_API_KEY")