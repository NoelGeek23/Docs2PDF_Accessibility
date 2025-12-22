"""
Docs2PDF - Convert documents to accessible PDFs with AI-powered enhancements.
"""

__version__ = "0.1.0"

# Load configuration first (auto-configures Tesseract if found)
import docs2pdf.config  # noqa: F401

from docs2pdf.main import convert_to_accessible_pdf, convert_with_step_by_step_api
from docs2pdf.batch_processor import process_batch, BatchProcessor
from docs2pdf.validator import validate_pdf_requirements, AccessibilityValidator
from docs2pdf.pdf_ocr import is_scanned_pdf, make_pdf_searchable, ocr_pdf
from docs2pdf.pdfix_validator import run_pdfix_validation, PDFixValidator
from docs2pdf.models import (
    AccessibilitySuggestion,
    HeadingSuggestion,
    TableSuggestion,
    AltTextSuggestion,
    ReadingOrderSuggestion,
    ListSuggestion,
    AccessibilityIssue,
    PACReport,
    SuggestionType,
    IssueSeverity,
)

__all__ = [
    "convert_to_accessible_pdf",
    "convert_with_step_by_step_api",
    "process_batch",
    "BatchProcessor",
    "validate_pdf_requirements",
    "AccessibilityValidator",
    "is_scanned_pdf",
    "make_pdf_searchable",
    "ocr_pdf",
    "run_pdfix_validation",
    "PDFixValidator",
    "AccessibilitySuggestion",
    "HeadingSuggestion",
    "TableSuggestion",
    "AltTextSuggestion",
    "ReadingOrderSuggestion",
    "ListSuggestion",
    "AccessibilityIssue",
    "PACReport",
    "SuggestionType",
    "IssueSeverity",
]

