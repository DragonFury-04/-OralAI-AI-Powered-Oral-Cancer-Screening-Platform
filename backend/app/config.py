import os
from pathlib import Path

from dotenv import load_dotenv


# Find the root directory of the OralAI project
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables from the project root
load_dotenv(BASE_DIR / ".env")


class Config:

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "development-secret-change-this"
    )

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    JSON_SORT_KEYS = False