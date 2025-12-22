"""Script to help configure Tesseract OCR path on Windows."""

import os
import sys
from pathlib import Path

def find_tesseract():
    """Try to find Tesseract installation."""
    common_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            return path
    return None

def test_tesseract(path: str):
    """Test if Tesseract works at the given path."""
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = path
        version = pytesseract.get_tesseract_version()
        return True, version
    except Exception as e:
        return False, str(e)

def main():
    print("="*60)
    print("Tesseract OCR Configuration Helper")
    print("="*60)
    
    # Try to find Tesseract
    tesseract_path = find_tesseract()
    
    if tesseract_path:
        print(f"\n[FOUND] Tesseract found at: {tesseract_path}")
        
        # Test it
        success, result = test_tesseract(tesseract_path)
        if success:
            print(f"[OK] Tesseract version: {result}")
            print("\nTo use this path, you have two options:")
            print("\nOption 1: Set environment variable (recommended)")
            print(f'  setx TESSERACT_CMD "{tesseract_path}"')
            print("  (Restart your terminal/Python after running this)")
            
            print("\nOption 2: Configure in code")
            print("  Add this at the start of your script:")
            print(f'  from docs2pdf.config import set_tesseract_path')
            print(f'  set_tesseract_path(r"{tesseract_path}")')
        else:
            print(f"[ERROR] Tesseract found but doesn't work: {result}")
    else:
        print("\n[NOT FOUND] Tesseract not found in common locations")
        print("\nYou need to:")
        print("1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Install it")
        print("3. Either:")
        print("   a) Add it to your PATH, OR")
        print("   b) Set TESSERACT_CMD environment variable, OR")
        print("   c) Use set_tesseract_path() in your code")
        
        # Ask user for path
        print("\nIf you know where Tesseract is installed, enter the full path:")
        user_path = input("Path (or press Enter to skip): ").strip()
        
        if user_path:
            user_path = user_path.strip('"\'')
            if os.path.exists(user_path):
                success, result = test_tesseract(user_path)
                if success:
                    print(f"[OK] Tesseract works! Version: {result}")
                    print(f"\nSet environment variable:")
                    print(f'  setx TESSERACT_CMD "{user_path}"')
                else:
                    print(f"[ERROR] Path exists but Tesseract doesn't work: {result}")
            else:
                print(f"[ERROR] Path not found: {user_path}")

if __name__ == "__main__":
    main()

