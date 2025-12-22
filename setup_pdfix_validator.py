"""Script to help configure PDFix PDF Accessibility Validator."""

import os
import sys
from pathlib import Path
import subprocess

def find_validator_jar():
    """Try to find PDFix validator jar file in common locations."""
    current_dir = os.getcwd()
    
    common_paths = [
        current_dir,  # Project root
        os.path.join(current_dir, "target"),  # Maven target
        os.path.join(current_dir, "lib"),
        os.path.expanduser("~/Downloads"),
        os.path.expanduser("~/Documents"),
        os.path.expanduser("~/PDFix"),
        r"C:\PDFix",
    ]
    
    # Look for jar files with "validate-pdf" or "pdfix" in name
    for base_path in common_paths:
        if not os.path.exists(base_path):
            continue
        try:
            for file in os.listdir(base_path):
                if file.endswith('.jar') and ('validate-pdf' in file.lower() or 'pdfix' in file.lower()):
                    full_path = os.path.join(base_path, file)
                    if os.path.exists(full_path):
                        return full_path
        except (OSError, PermissionError):
            continue
    return None

def test_validator(validator_jar_path: str):
    """Test if PDFix validator works at the given path."""
    try:
        # Test if Java is available
        java_result = subprocess.run(
            ["java", "-version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if java_result.returncode != 0:
            return False, "Java not found or not working"
        
        # Test if jar file exists
        if not os.path.exists(validator_jar_path):
            return False, f"File not found: {validator_jar_path}"
        
        if not validator_jar_path.lower().endswith('.jar'):
            return False, "File is not a .jar file"
        
        return True, "PDFix validator jar file found and appears valid"
    except FileNotFoundError:
        return False, "Java not found in PATH"
    except Exception as e:
        return False, f"Error testing validator: {str(e)}"

def main():
    print("="*60)
    print("PDFix PDF Accessibility Validator Configuration Helper")
    print("="*60)
    print("\nThis tool validates PDF accessibility using PDFix validator.")
    print("Repository: https://github.com/pdfix/action-validate-pdf-pdfix-java")
    
    # Try to find validator
    validator_path = find_validator_jar()
    
    if validator_path:
        print(f"\n[FOUND] Validator jar found at: {validator_path}")
        
        # Test it
        success, message = test_validator(validator_path)
        if success:
            print(f"[OK] {message}")
            print("\nPDFix validator is ready to use!")
            print("\nTo use this path, you have options:")
            print("\nOption 1: Pass as parameter (recommended)")
            print("  When calling functions, use:")
            print(f'  pac_jar_path=r"{validator_path}"')
            print("  (Note: parameter name is 'pac_jar_path' for backwards compatibility)")
            
            print("\nOption 2: Place jar in project root")
            print("  The library will automatically find it if named 'validate-pdf*.jar'")
        else:
            print(f"[ERROR] {message}")
    else:
        print("\n[NOT FOUND] PDFix validator jar not found in common locations")
        print("\nTo set up PDFix validator:")
        print("1. Clone the repository:")
        print("   git clone https://github.com/pdfix/action-validate-pdf-pdfix-java")
        print("2. Build the project (requires Maven and PDFix SDK):")
        print("   cd action-validate-pdf-pdfix-java")
        print("   mvn compile")
        print("   mvn package")
        print("3. The jar file will be in the 'target' directory")
        print("4. Copy it to your project root or specify the path")
        
        # Ask user for path
        print("\nIf you already have the jar file, enter the full path:")
        user_path = input("Path (or press Enter to skip): ").strip()
        
        if user_path:
            user_path = user_path.strip('"\'')
            user_path = os.path.expanduser(user_path)
            user_path = os.path.abspath(user_path)
            
            if os.path.exists(user_path):
                success, message = test_validator(user_path)
                if success:
                    print(f"\n[OK] {message}")
                    print(f"\nValidator configured at: {user_path}")
                    print("\nUse this path in your code:")
                    print(f'  pac_jar_path=r"{user_path}"')
                else:
                    print(f"\n[ERROR] {message}")
            else:
                print(f"\n[ERROR] File not found: {user_path}")
    
    print("\n" + "="*60)
    print("Documentation:")
    print("  https://github.com/pdfix/action-validate-pdf-pdfix-java")
    print("="*60)

if __name__ == "__main__":
    main()

