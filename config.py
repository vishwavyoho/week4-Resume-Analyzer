
import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv(
    "APP_NAME",
    "AI Resume Analyzer"
)

MAX_FILE_SIZE_MB = int(
    os.getenv("MAX_FILE_SIZE_MB", "2")
)

MAX_RESUME_TOKENS = int(
    os.getenv("MAX_RESUME_TOKENS", "5000")
)

MAX_BATCH_SIZE = int(
    os.getenv("MAX_BATCH_SIZE", "5")
)

MAX_FILE_SIZE = MAX_FILE_SIZE_MB * 1024 * 1024
