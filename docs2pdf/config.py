"""Configuration settings for Docs2PDF."""

import os
from typing import Optional

# Load environment variables from .env file if available
try:
    from docs2pdf.env_config import get_tesseract_cmd
    _tesseract_env = get_tesseract_cmd()
except ImportError:
    _tesseract_env = None

# Tesseract OCR path - set this if Tesseract is not in your PATH
TESSERACT_CMD: Optional[str] = _tesseract_env or os.getenv("TESSERACT_CMD")

# Auto-detect Tesseract in common Windows locations if not in PATH
if not TESSERACT_CMD:
    import platform
    if platform.system() == "Windows":
        common_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
        ]
        for path in common_paths:
            if os.path.exists(path):
                TESSERACT_CMD = path
                break

# If TESSERACT_CMD is set (env var or auto-detected), configure pytesseract
if TESSERACT_CMD:
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
    except ImportError:
        pass  # pytesseract not installed

def set_tesseract_path(path: str):
    """
    Set the path to Tesseract executable.
    
    Use this if Tesseract is installed but not in your PATH.
    
    Args:
        path: Full path to tesseract.exe (e.g., r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe')
    """
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = path
        global TESSERACT_CMD
        TESSERACT_CMD = path
    except ImportError:
        raise ImportError("pytesseract is required. Install it with: pip install pytesseract")
