"""PDFix PDF Accessibility Validator runner."""

import subprocess
import os
import re
from pathlib import Path
from typing import Optional, List, Dict

from docs2pdf.models import PACReport, AccessibilityIssue, IssueSeverity


class PDFixValidator:
    """Run PDFix PDF Accessibility Validator tests on PDF files."""
    
    def __init__(self, validator_jar_path: Optional[str] = None):
        """
        Initialize PDFix validator.
        
        Args:
            validator_jar_path: Path to PDFix validator jar file. If None, will search common locations.
        """
        self.validator_jar_path = validator_jar_path or self._find_validator_jar()
        self.java_available = self._check_java()
    
    def _find_validator_jar(self) -> Optional[str]:
        """Try to find PDFix validator jar file in common locations."""
        # Get current directory (project root)
        current_dir = os.getcwd()
        
        # Common jar file names for PDFix validator
        jar_names = [
            "validate-pdf-*.jar",
            "net.pdfix.validate-pdf-*.jar",
            "validate-pdf.jar",
        ]
        
        common_paths = [
            current_dir,  # Project root
            os.path.join(current_dir, "target"),  # Maven target directory
            os.path.join(current_dir, "lib"),
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/PDFix"),
            r"C:\PDFix",
        ]
        
        # Search for jar files in common locations
        for base_path in common_paths:
            if not os.path.exists(base_path):
                continue
                
            # Look for jar files matching PDFix validator patterns
            try:
                for file in os.listdir(base_path):
                    if file.endswith('.jar') and ('validate-pdf' in file.lower() or 'pdfix' in file.lower()):
                        full_path = os.path.join(base_path, file)
                        if os.path.exists(full_path):
                            return full_path
            except (OSError, PermissionError):
                continue
        
        return None
    
    def _check_java(self) -> bool:
        """Check if Java is available."""
        try:
            subprocess.run(["java", "-version"], capture_output=True, check=True, timeout=5)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def run_validation(self, pdf_path: str, operation: str = "duplicate-mcid") -> PACReport:
        """
        Run PDFix validation on a PDF file.
        
        Args:
            pdf_path: Path to PDF file to test
            operation: Validation operation (default: "duplicate-mcid")
        
        Returns:
            PACReport with test results (using same model for compatibility)
        """
        if not self.java_available:
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="java_setup_error",
                    severity=IssueSeverity.ERROR,
                    description="Java runtime not found. PDFix validator requires Java to run.",
                    explanation="Install Java JDK or JRE to use PDFix validation."
                )]
            )
        
        if not self.validator_jar_path or not os.path.exists(self.validator_jar_path):
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="validator_setup_error",
                    severity=IssueSeverity.ERROR,
                    description=f"PDFix validator jar file not found",
                    explanation="Download and build PDFix validator from https://github.com/pdfix/action-validate-pdf-pdfix-java. Place the jar file in the project root or specify the path."
                )]
            )
        
        if not os.path.exists(pdf_path):
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="file_not_found",
                    severity=IssueSeverity.ERROR,
                    description=f"PDF file not found: {pdf_path}",
                )]
            )
        
        # Run PDFix validator
        try:
            # PDFix validator command: java -jar validate-pdf-{version}.jar duplicate-mcid -i "path/to/file.pdf"
            cmd = ["java", "-jar", self.validator_jar_path, operation, "-i", pdf_path]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            # Parse PDFix validator output
            return self._parse_validator_output(result.stdout, result.stderr, result.returncode, pdf_path)
            
        except subprocess.TimeoutExpired:
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="validator_timeout",
                    severity=IssueSeverity.ERROR,
                    description="PDFix validator test timed out after 5 minutes",
                )]
            )
        except Exception as e:
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="validator_error",
                    severity=IssueSeverity.ERROR,
                    description=f"Error running PDFix validator: {str(e)}",
                )]
            )
    
    def _parse_validator_output(self, stdout: str, stderr: str, return_code: int, pdf_path: str) -> PACReport:
        """
        Parse PDFix validator output and create a report.
        
        Based on PDFix validator output format:
        - Return code 0: success, no duplicate MCIDs
        - Return code 1-100: count of duplicate MCIDs found
        - Return code 101+: error
        """
        errors = []
        warnings = []
        
        raw_output = stdout + "\n" + stderr
        
        # Check return code
        # 0 = no issues found
        # 1-100 = count of duplicate MCIDs
        # 101+ = error
        if return_code == 0:
            passed = True
        elif return_code < 101:
            # Found duplicate MCIDs
            passed = False
            duplicate_count = return_code
            
            # Parse duplicate MCID details from output
            # Format from PDFix validator:
            # Duplicate MCID Found:
            #   MCID      : 9
            #   Page      : 26
            #   Index     : 32
            #   Type      : text
            #   BBox      : [240.12, 455.95, 297.72, 457.32]
            #   Content   : Friday
            
            mcid_pattern = r"MCID\s+:\s+(\d+)"
            page_pattern = r"Page\s+:\s+(\d+)"
            content_pattern = r"Content\s+:\s+(.+)"
            
            mcid_matches = re.findall(mcid_pattern, raw_output)
            page_matches = re.findall(page_pattern, raw_output)
            content_matches = re.findall(content_pattern, raw_output)
            
            # Create error for each duplicate MCID found
            for i in range(min(duplicate_count, len(mcid_matches))):
                mcid = mcid_matches[i] if i < len(mcid_matches) else "unknown"
                page = page_matches[i] if i < len(page_matches) else "unknown"
                content = content_matches[i] if i < len(content_matches) else ""
                
                errors.append(AccessibilityIssue(
                    issue_type="duplicate_mcid",
                    severity=IssueSeverity.ERROR,
                    description=f"Duplicate MCID {mcid} found on page {page}",
                    page_number=int(page) if page.isdigit() else None,
                    explanation=f"Duplicate Marked Content Identifier (MCID) {mcid} can cause accessibility issues for screen readers. Content: {content[:50]}",
                    remediation="Review PDF structure and ensure each MCID is unique. This usually indicates improper PDF tagging."
                ))
        else:
            # Error occurred
            passed = False
            errors.append(AccessibilityIssue(
                issue_type="validator_error",
                severity=IssueSeverity.ERROR,
                description=f"PDFix validator error (return code: {return_code})",
                explanation=raw_output[:500] if raw_output else "Unknown error occurred",
            ))
        
        # If no errors were parsed but return code indicates issues, create generic error
        if not passed and not errors:
            if return_code > 0 and return_code < 101:
                errors.append(AccessibilityIssue(
                    issue_type="duplicate_mcid",
                    severity=IssueSeverity.ERROR,
                    description=f"Found {return_code} duplicate MCID(s) in PDF",
                    explanation="Duplicate Marked Content Identifiers (MCIDs) can cause accessibility issues for screen readers.",
                    remediation="Review PDF structure and ensure proper tagging with unique MCIDs."
                ))
            else:
                errors.append(AccessibilityIssue(
                    issue_type="validator_error",
                    severity=IssueSeverity.ERROR,
                    description="PDFix validator reported an error",
                    explanation=raw_output[:500] if raw_output else "Check validator output for details",
                ))
        
        return PACReport(
            pdf_path=pdf_path,
            passed=passed,
            errors=errors,
            warnings=warnings,
            raw_output=raw_output
        )


def run_pdfix_validation(pdf_path: str, validator_jar_path: Optional[str] = None) -> PACReport:
    """
    Run PDFix validation on a PDF file.
    
    Args:
        pdf_path: Path to PDF file
        validator_jar_path: Optional path to PDFix validator jar file
    
    Returns:
        PACReport with test results (using PACReport model for compatibility)
    """
    validator = PDFixValidator(validator_jar_path)
    return validator.run_validation(pdf_path)


# Alias for backwards compatibility - use PDFix validator instead of PAC
def run_pac_test(pdf_path: str, pac_jar_path: Optional[str] = None) -> PACReport:
    """
    Run PDF accessibility validation (uses PDFix validator).
    
    This is an alias that uses PDFix validator instead of PAC for compatibility.
    
    Args:
        pdf_path: Path to PDF file
        pac_jar_path: Path to PDFix validator jar file (kept for API compatibility)
    
    Returns:
        PACReport with test results
    """
    return run_pdfix_validation(pdf_path, pac_jar_path)


# Keep PACRunner class for backwards compatibility, but use PDFix
class PACRunner(PDFixValidator):
    """Backwards-compatible alias - uses PDFix validator instead of PAC."""
    
    def run_pac_test(self, pdf_path: str, output_dir: Optional[str] = None) -> PACReport:
        """Run validation test (uses PDFix validator)."""
        return self.run_validation(pdf_path)

