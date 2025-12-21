"""PAC (PDF Accessibility Checker) test runner."""

import subprocess
import os
import re
import json
from pathlib import Path
from typing import Optional, List, Dict
import shutil

from docs2pdf.models import PACReport, AccessibilityIssue, IssueSeverity


class PACRunner:
    """Run PAC tests on PDF files."""
    
    def __init__(self, pac_jar_path: Optional[str] = None):
        """
        Initialize PAC runner.
        
        Args:
            pac_jar_path: Path to PAC jar file. If None, will search common locations.
        """
        self.pac_jar_path = pac_jar_path or self._find_pac_jar()
        self.java_available = self._check_java()
    
    def _find_pac_jar(self) -> Optional[str]:
        """Try to find PAC jar file in common locations."""
        common_paths = [
            "pac.jar",
            "PAC.jar",
            os.path.expanduser("~/PAC/pac.jar"),
            os.path.expanduser("~/Downloads/pac.jar"),
            "/usr/local/bin/pac.jar",
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def _check_java(self) -> bool:
        """Check if Java is available."""
        try:
            subprocess.run(["java", "-version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def run_pac_test(self, pdf_path: str, output_dir: Optional[str] = None) -> PACReport:
        """
        Run PAC test on a PDF file.
        
        Args:
            pdf_path: Path to PDF file to test
            output_dir: Optional directory for PAC output files
        
        Returns:
            PACReport with test results
        """
        if not self.java_available:
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="pac_setup_error",
                    severity=IssueSeverity.ERROR,
                    description="Java runtime not found. PAC requires Java to run.",
                    explanation="Install Java JDK or JRE to use PAC testing."
                )]
            )
        
        if not self.pac_jar_path or not os.path.exists(self.pac_jar_path):
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="pac_setup_error",
                    severity=IssueSeverity.ERROR,
                    description=f"PAC jar file not found at {self.pac_jar_path}",
                    explanation="Download PAC from https://pac.pdf-accessibility.org/ and specify the path."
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
        
        # Run PAC
        try:
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # PAC command: java -jar pac.jar <pdf-file>
            cmd = ["java", "-jar", self.pac_jar_path, pdf_path]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            # Parse PAC output
            return self._parse_pac_output(result.stdout, result.stderr, pdf_path)
            
        except subprocess.TimeoutExpired:
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="pac_timeout",
                    severity=IssueSeverity.ERROR,
                    description="PAC test timed out after 5 minutes",
                )]
            )
        except Exception as e:
            return PACReport(
                pdf_path=pdf_path,
                passed=False,
                errors=[AccessibilityIssue(
                    issue_type="pac_error",
                    severity=IssueSeverity.ERROR,
                    description=f"Error running PAC: {str(e)}",
                )]
            )
    
    def _parse_pac_output(self, stdout: str, stderr: str, pdf_path: str) -> PACReport:
        """
        Parse PAC output and create a report.
        
        Note: PAC output format may vary. This is a basic parser.
        """
        errors = []
        warnings = []
        info = []
        
        raw_output = stdout + "\n" + stderr
        
        # Look for common error patterns in PAC output
        # PAC typically reports issues in a structured format
        # This is a simplified parser - may need adjustment based on actual PAC output
        
        # Check for "passed" or "failed" indicators
        passed = True
        
        # Common patterns (adjust based on actual PAC output format)
        error_patterns = [
            r"ERROR[:\s]+(.+)",
            r"Error[:\s]+(.+)",
            r"Failed[:\s]+(.+)",
        ]
        
        warning_patterns = [
            r"WARNING[:\s]+(.+)",
            r"Warning[:\s]+(.+)",
        ]
        
        info_patterns = [
            r"INFO[:\s]+(.+)",
            r"Information[:\s]+(.+)",
        ]
        
        for pattern in error_patterns:
            matches = re.finditer(pattern, raw_output, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                errors.append(AccessibilityIssue(
                    issue_type="pac_error",
                    severity=IssueSeverity.ERROR,
                    description=match.group(1).strip(),
                ))
                passed = False
        
        for pattern in warning_patterns:
            matches = re.finditer(pattern, raw_output, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                warnings.append(AccessibilityIssue(
                    issue_type="pac_warning",
                    severity=IssueSeverity.WARNING,
                    description=match.group(1).strip(),
                ))
        
        for pattern in info_patterns:
            matches = re.finditer(pattern, raw_output, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                info.append(AccessibilityIssue(
                    issue_type="pac_info",
                    severity=IssueSeverity.INFO,
                    description=match.group(1).strip(),
                ))
        
        # If no issues found but output exists, check for success indicators
        if not errors and not warnings:
            if "passed" in raw_output.lower() or "success" in raw_output.lower():
                passed = True
            elif "failed" in raw_output.lower() or "error" in raw_output.lower():
                passed = False
                # If we couldn't parse specific errors, add a generic one
                if not errors:
                    errors.append(AccessibilityIssue(
                        issue_type="pac_check_failed",
                        severity=IssueSeverity.ERROR,
                        description="PAC test failed. Check output for details.",
                        explanation=raw_output[:500]  # Include first 500 chars of output
                    ))
        
        return PACReport(
            pdf_path=pdf_path,
            passed=passed,
            errors=errors,
            warnings=warnings,
            info=info,
            raw_output=raw_output
        )
    
    def compare_reports(self, before: PACReport, after: PACReport) -> Dict:
        """Compare two PAC reports to show improvements."""
        return {
            "before": {
                "passed": before.passed,
                "error_count": len(before.errors),
                "warning_count": len(before.warnings),
            },
            "after": {
                "passed": after.passed,
                "error_count": len(after.errors),
                "warning_count": len(after.warnings),
            },
            "improvement": {
                "errors_fixed": len(before.errors) - len(after.errors),
                "warnings_fixed": len(before.warnings) - len(after.warnings),
                "passed_improved": after.passed and not before.passed,
            }
        }


def run_pac_test(pdf_path: str, pac_jar_path: Optional[str] = None) -> PACReport:
    """
    Run PAC test on a PDF file.
    
    Args:
        pdf_path: Path to PDF file
        pac_jar_path: Optional path to PAC jar file
    
    Returns:
        PACReport with test results
    """
    runner = PACRunner(pac_jar_path)
    return runner.run_pac_test(pdf_path)

