"""Quick test script to verify installation and basic functionality."""

import sys

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        from docs2pdf import (
            convert_to_accessible_pdf,
            process_batch,
            validate_pdf_requirements,
            is_scanned_pdf,
        )
        print("[OK] All imports successful")
        return True
    except ImportError as e:
        print(f"[ERROR] Import error: {e}")
        return False

def test_dependencies():
    """Test that external dependencies are available."""
    print("\nTesting dependencies...")
    
    # Test pypdf
    try:
        import pypdf
        print(f"[OK] pypdf: {pypdf.__version__}")
    except ImportError:
        print("[ERROR] pypdf not found")
    
    # Test openai
    try:
        import openai
        print(f"[OK] openai: {openai.__version__}")
    except ImportError:
        print("[ERROR] openai not found")
    
    # Test pytesseract
    try:
        import pytesseract
        print("[OK] pytesseract installed")
        try:
            version = pytesseract.get_tesseract_version()
            print(f"  Tesseract version: {version}")
        except Exception:
            print("  [WARNING] Tesseract not found in PATH")
    except ImportError:
        print("[ERROR] pytesseract not found")
    
    # Test Java
    import subprocess
    try:
        result = subprocess.run(["java", "-version"], capture_output=True, text=True)
        if result.returncode == 0:
            print("[OK] Java installed")
        else:
            print("[ERROR] Java not found")
    except FileNotFoundError:
        print("[ERROR] Java not found in PATH")
    
    # Test pdf2image
    try:
        import pdf2image
        print("[OK] pdf2image installed")
    except ImportError:
        print("[ERROR] pdf2image not found")

def test_openai_key():
    """Test if OpenAI API key is set."""
    import os
    print("\nTesting OpenAI API key...")
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"[OK] OPENAI_API_KEY found (length: {len(api_key)})")
        return True
    else:
        print("[WARNING] OPENAI_API_KEY not set in environment")
        print("  Set it with: export OPENAI_API_KEY='your-key'")
        return False

if __name__ == "__main__":
    print("="*60)
    print("Docs2PDF Installation Test")
    print("="*60)
    
    imports_ok = test_imports()
    test_dependencies()
    api_key_ok = test_openai_key()
    
    print("\n" + "="*60)
    if imports_ok:
        print("[SUCCESS] Installation looks good!")
        if not api_key_ok:
            print("\n[WARNING] Remember to set OPENAI_API_KEY before using the library")
        print("\nNext steps:")
        print("1. Set OPENAI_API_KEY environment variable")
        print("2. Download PAC jar file")
        print("3. Test with a sample document")
        print("4. See NEXT_STEPS.md for detailed instructions")
    else:
        print("[ERROR] Installation has issues - check errors above")
        print("\nRun: pip install -e .")
    print("="*60)

