"""Environment variable configuration loader."""

import os
from pathlib import Path
from typing import Optional

# Try to load from .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    # Load .env file from project root
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
except ImportError:
    # python-dotenv not installed, skip .env loading
    pass


def get_openai_api_key() -> Optional[str]:
    """Get OpenAI API key from environment variable."""
    return os.getenv("OPENAI_API_KEY")


def get_tesseract_cmd() -> Optional[str]:
    """Get Tesseract command path from environment variable."""
    return os.getenv("TESSERACT_CMD")


def get_pdfix_validator_path() -> Optional[str]:
    """Get PDFix validator jar path from environment variable."""
    return os.getenv("PDFIX_VALIDATOR_JAR_PATH")


def get_log_level() -> str:
    """Get logging level from environment variable (default: INFO)."""
    return os.getenv("LOG_LEVEL", "INFO")

