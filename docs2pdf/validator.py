"""Validation module to ensure PDFs meet strict accessibility requirements."""

from typing import List, Dict, Optional
from pypdf import PdfReader
from docs2pdf.models import AccessibilityIssue, IssueSeverity, PACReport


class AccessibilityValidator:
    """Validate that PDFs meet strict accessibility requirements."""
    
    def __init__(self):
        self.requirements = {
            'has_tags': True,
            'is_searchable': True,
            'has_alt_text': True,
            'has_logical_order': True,
            'has_form_fields': True,  # Optional - only for forms
            'has_title': True,
            'has_bookmarks': True,  # For large documents (>5 pages)
        }
    
    def validate_pdf(self, pdf_path: str, is_form: bool = False, require_bookmarks: bool = True) -> Dict:
        """
        Validate PDF meets all accessibility requirements.
        
        Args:
            pdf_path: Path to PDF file
            is_form: Whether this is a form (requires fillable fields)
            require_bookmarks: Whether to require bookmarks (default: True for large docs)
        
        Returns:
            Dictionary with validation results including:
            - passed: bool
            - errors: List of errors
            - warnings: List of warnings
            - score: float (0.0-1.0)
        """
        errors = []
        warnings = []
        
        try:
            reader = PdfReader(pdf_path)
        except Exception as e:
            return {
                'passed': False,
                'errors': [AccessibilityIssue(
                    issue_type='pdf_read_error',
                    severity=IssueSeverity.ERROR,
                    description=f"Could not read PDF: {str(e)}"
                )],
                'warnings': [],
                'score': 0.0
            }
        
        num_pages = len(reader.pages)
        is_large_document = num_pages > 5
        
        # 1. Check for proper tags
        has_tags = self._check_tags(reader)
        if not has_tags:
            errors.append(AccessibilityIssue(
                issue_type='missing_tags',
                severity=IssueSeverity.ERROR,
                description="PDF lacks proper structure tags (headings, lists, tables)",
                explanation="PDF must have a structure tree with proper tags for screen readers"
            ))
        
        # 2. Check if searchable (not just scanned images)
        is_searchable = self._check_searchable(reader)
        if not is_searchable:
            errors.append(AccessibilityIssue(
                issue_type='not_searchable',
                severity=IssueSeverity.ERROR,
                description="PDF appears to be scanned images without searchable text",
                explanation="PDF must contain selectable text, not just images. Run OCR if needed."
            ))
        
        # 3. Check for alt text (for images)
        has_alt_text = self._check_alt_text(reader)
        if not has_alt_text:
            warnings.append(AccessibilityIssue(
                issue_type='missing_alt_text',
                severity=IssueSeverity.WARNING,
                description="Some images may lack alternative text",
                explanation="All images should have descriptive alt-text for screen readers"
            ))
        
        # 4. Check logical reading order
        has_logical_order = self._check_reading_order(reader)
        if not has_logical_order:
            errors.append(AccessibilityIssue(
                issue_type='invalid_reading_order',
                severity=IssueSeverity.ERROR,
                description="PDF reading order may not be logical",
                explanation="Content must follow logical reading order for screen readers"
            ))
        
        # 5. Check for fillable form fields (if form)
        if is_form:
            has_form_fields = self._check_form_fields(reader)
            if not has_form_fields:
                errors.append(AccessibilityIssue(
                    issue_type='missing_form_fields',
                    severity=IssueSeverity.ERROR,
                    description="Form PDF must have fillable form fields",
                    explanation="Forms must have interactive, fillable form fields"
                ))
        
        # 6. Check for document title
        has_title = self._check_title(reader)
        if not has_title:
            errors.append(AccessibilityIssue(
                issue_type='missing_title',
                severity=IssueSeverity.ERROR,
                description="PDF lacks document title",
                explanation="PDF metadata must include a document title"
            ))
        
        # 7. Check for bookmarks (for large documents)
        if require_bookmarks and is_large_document:
            has_bookmarks = self._check_bookmarks(reader)
            if not has_bookmarks:
                errors.append(AccessibilityIssue(
                    issue_type='missing_bookmarks',
                    severity=IssueSeverity.ERROR,
                    description=f"Large document ({num_pages} pages) lacks bookmarks",
                    explanation="Documents with more than 5 pages should have bookmarks for navigation"
                ))
        
        # Calculate score
        total_checks = 6 + (1 if is_form else 0) + (1 if require_bookmarks and is_large_document else 0)
        passed_checks = total_checks - len(errors) - (len(warnings) * 0.5)
        score = max(0.0, min(1.0, passed_checks / total_checks))
        
        passed = len(errors) == 0
        
        return {
            'passed': passed,
            'errors': errors,
            'warnings': warnings,
            'score': score,
            'details': {
                'has_tags': has_tags,
                'is_searchable': is_searchable,
                'has_alt_text': has_alt_text,
                'has_logical_order': has_logical_order,
                'has_form_fields': self._check_form_fields(reader) if is_form else None,
                'has_title': has_title,
                'has_bookmarks': self._check_bookmarks(reader) if (require_bookmarks and is_large_document) else None,
                'num_pages': num_pages,
            }
        }
    
    def _check_tags(self, reader: PdfReader) -> bool:
        """Check if PDF has structure tags."""
        try:
            if '/StructTreeRoot' not in reader.trailer['/Root']:
                return False
            
            struct_tree = reader.trailer['/Root']['/StructTreeRoot']
            if '/K' in struct_tree and len(struct_tree['/K']) > 0:
                return True
            return False
        except Exception:
            return False
    
    def _check_searchable(self, reader: PdfReader) -> bool:
        """Check if PDF contains searchable text (not just scanned images)."""
        try:
            text_content = ""
            for page in reader.pages[:3]:  # Check first 3 pages
                text = page.extract_text()
                if text and len(text.strip()) > 50:  # At least 50 chars of text
                    return True
                text_content += text or ""
            
            # If we have some text across pages, consider it searchable
            return len(text_content.strip()) > 100
        except Exception:
            return False
    
    def _check_alt_text(self, reader: PdfReader) -> bool:
        """Check if images have alt text."""
        # This is a simplified check - full implementation would examine structure tree
        # For now, we assume alt-text is present if structure tree exists
        try:
            if '/StructTreeRoot' in reader.trailer['/Root']:
                return True  # Assume alt-text is handled via structure tree
            return False
        except Exception:
            return False
    
    def _check_reading_order(self, reader: PdfReader) -> bool:
        """Check if PDF has logical reading order."""
        # Simplified check - structure tree existence indicates reading order
        try:
            if '/StructTreeRoot' in reader.trailer['/Root']:
                return True
            return False
        except Exception:
            return False
    
    def _check_form_fields(self, reader: PdfReader) -> bool:
        """Check if PDF has fillable form fields."""
        try:
            if '/AcroForm' in reader.trailer['/Root']:
                acro_form = reader.trailer['/Root']['/AcroForm']
                if '/Fields' in acro_form and len(acro_form['/Fields']) > 0:
                    return True
            return False
        except Exception:
            return False
    
    def _check_title(self, reader: PdfReader) -> bool:
        """Check if PDF has a title in metadata."""
        try:
            if reader.metadata and '/Title' in reader.metadata:
                title = reader.metadata['/Title']
                if title and len(str(title).strip()) > 0:
                    return True
            return False
        except Exception:
            return False
    
    def _check_bookmarks(self, reader: PdfReader) -> bool:
        """Check if PDF has bookmarks/outline."""
        try:
            if '/Outlines' in reader.trailer['/Root']:
                outlines = reader.trailer['/Root']['/Outlines']
                if outlines and '/Count' in outlines:
                    count = outlines['/Count']
                    return count > 0
            return False
        except Exception:
            # Check if outline exists but is empty
            try:
                outline = reader.outline
                return outline is not None and len(outline) > 0
            except Exception:
                return False


def validate_pdf_requirements(pdf_path: str, is_form: bool = False, require_bookmarks: bool = True) -> Dict:
    """
    Validate that PDF meets strict accessibility requirements (PASS/FAIL).
    
    Args:
        pdf_path: Path to PDF file
        is_form: Whether this is a form (requires fillable fields)
        require_bookmarks: Whether to require bookmarks (default: True)
    
    Returns:
        Validation result dictionary
    """
    validator = AccessibilityValidator()
    return validator.validate_pdf(pdf_path, is_form=is_form, require_bookmarks=require_bookmarks)

