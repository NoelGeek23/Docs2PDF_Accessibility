"""Main workflow for converting documents to accessible PDFs."""

import os
from pathlib import Path
from typing import Optional, Dict, List

from docs2pdf.converter import convert_to_pdf, load_document
from docs2pdf.accessibility import enhance_pdf_accessibility
from docs2pdf.ai_analyzer import analyze_accessibility, AIAnalyzer
from docs2pdf.interactive import review_suggestions, InteractiveReviewer
from docs2pdf.pdfix_validator import run_pdfix_validation, PDFixValidator
# For backward compatibility, run_pac_test is an alias for run_pdfix_validation
run_pac_test = run_pdfix_validation
from docs2pdf.validator import validate_pdf_requirements
from docs2pdf.pdf_ocr import is_scanned_pdf, make_pdf_searchable
from docs2pdf.models import AccessibilitySuggestion, PACReport


def convert_to_accessible_pdf(
    input_path: str,
    output_path: Optional[str] = None,
    openai_api_key: Optional[str] = None,
    interactive: bool = True,
    run_pac: bool = True,
    pac_jar_path: Optional[str] = None,
    metadata: Optional[Dict[str, str]] = None,
    use_ocr: bool = True,
    auto_accept_confidence_threshold: float = 0.9,
) -> Dict:
    """
    Convert a document to an accessible PDF with AI-powered enhancements.
    
    Args:
        input_path: Path to input document (Word, PowerPoint, image, etc.)
        output_path: Optional output PDF path (defaults to input path with .pdf extension)
        openai_api_key: OpenAI API key (can also be set via OPENAI_API_KEY env var)
        interactive: If True, interactively review AI suggestions (default: True)
        run_pac: If True, run PAC accessibility tests after conversion (default: True)
        pac_jar_path: Optional path to PAC jar file
        metadata: Optional PDF metadata (title, author, language)
        use_ocr: Whether to use OCR for images (default: True)
        auto_accept_confidence_threshold: Confidence threshold for auto-accepting suggestions (when non-interactive)
    
    Returns:
        Dictionary with conversion results including:
        - output_path: Path to generated PDF
        - suggestions: List of AI suggestions
        - accepted_suggestions: List of accepted suggestions
        - pac_report: PAC test report (if run_pac=True)
        - summary: Summary of the conversion process
    """
    # Get API key from parameter or environment
    if not openai_api_key:
        try:
            from docs2pdf.env_config import get_openai_api_key
            openai_api_key = get_openai_api_key()
        except ImportError:
            openai_api_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_api_key:
            raise ValueError(
                "OpenAI API key required. Provide via parameter, OPENAI_API_KEY environment variable, or .env file."
            )
    
    # Set default output path
    if output_path is None:
        output_path = str(Path(input_path).with_suffix('.pdf'))
    
    # Step 1: Convert document to PDF (skip if already PDF)
    print(f"Processing {input_path}...")
    input_path_obj = Path(input_path)
    if input_path_obj.suffix.lower() == '.pdf':
        # Already a PDF, use it directly
        initial_pdf_path = input_path
        print(f"Input is already a PDF: {initial_pdf_path}")
    else:
        # Convert to PDF
        print(f"Converting {input_path} to PDF...")
        initial_pdf_path = convert_to_pdf(input_path, output_path, use_ocr=use_ocr)
        print(f"Initial PDF created: {initial_pdf_path}")
    
    # Step 2: Analyze with AI
    print("\nAnalyzing document with AI for accessibility improvements...")
    try:
        suggestions = analyze_accessibility(initial_pdf_path, openai_api_key)
        print(f"Found {len(suggestions)} accessibility suggestions")
    except Exception as e:
        print(f"Warning: AI analysis failed: {e}")
        print("Continuing with basic accessibility enhancements...")
        suggestions = []
    
    # Step 3: Review suggestions (interactive or automatic)
    if suggestions:
        print("\nReviewing suggestions...")
        accepted_suggestions = review_suggestions(
            suggestions,
            interactive=interactive,
            auto_accept_confidence_threshold=auto_accept_confidence_threshold
        )
        print(f"Accepted {len(accepted_suggestions)} suggestions")
    else:
        accepted_suggestions = []
    
    # Step 3.5: Check if PDF needs OCR (for scanned PDFs)
    needs_ocr = is_scanned_pdf(initial_pdf_path)
    if needs_ocr:
        print("\nPDF appears to be scanned. Making it searchable with OCR...")
        initial_pdf_path = make_pdf_searchable(initial_pdf_path, initial_pdf_path)
    
    # Step 4: Apply suggestions and enhance PDF
    if accepted_suggestions:
        print("\nApplying accepted suggestions to PDF...")
        enhanced_pdf_path = enhance_pdf_accessibility(
            initial_pdf_path,
            suggestions=accepted_suggestions,
            metadata=metadata,
            output_path=output_path
        )
        final_pdf_path = enhanced_pdf_path
    else:
        # Still enhance with basic structure even if no suggestions
        print("\nAdding basic accessibility structure...")
        final_pdf_path = enhance_pdf_accessibility(
            initial_pdf_path,
            suggestions=None,
            metadata=metadata,
            output_path=output_path
        )
    
    print(f"Enhanced PDF created: {final_pdf_path}")
    
    # Step 4.5: Add bookmarks if document is large
    num_pages = 0
    try:
        from pypdf import PdfReader
        reader = PdfReader(final_pdf_path)
        num_pages = len(reader.pages)
        if num_pages > 5:
            print("\nAdding bookmarks for large document...")
            # Generate bookmarks from headings if available
            # This would be enhanced with actual heading detection
            from docs2pdf.accessibility import PDFAccessibilityEnhancer
            enhancer = PDFAccessibilityEnhancer(final_pdf_path)
            enhancer.add_basic_structure()
            # Generate simple bookmarks (one per section/page)
            bookmarks = [
                {'title': f'Page {i+1}', 'page': i, 'level': 0}
                for i in range(min(20, num_pages))  # Limit to 20 bookmarks
            ]
            enhancer.add_bookmarks(bookmarks)
            final_pdf_path = enhancer.save(final_pdf_path)
    except Exception as e:
        print(f"Warning: Could not add bookmarks: {e}")
    
    # Step 4.6: Validate requirements
    print("\nValidating accessibility requirements...")
    is_form = 'form' in Path(input_path).name.lower()
    validation_result = validate_pdf_requirements(
        final_pdf_path,
        is_form=is_form,
        require_bookmarks=num_pages > 5
    )
    
    if validation_result['passed']:
        print("✓ All accessibility requirements met!")
    else:
        print(f"✗ Validation found {len(validation_result['errors'])} errors")
        for error in validation_result['errors'][:5]:  # Show first 5 errors
            print(f"  - {error.description}")
    
    # Step 5: Run PDFix validation tests
    pac_report = None
    if run_pac:
        print("\nRunning PDFix accessibility validation...")
        try:
            pac_report = run_pdfix_validation(final_pdf_path, pac_jar_path)  # Uses PDFix validator
            if pac_report.passed:
                print("✓ PDFix validation passed!")
            else:
                print(f"✗ PDFix validation found {len(pac_report.errors)} errors and {len(pac_report.warnings)} warnings")
        except Exception as e:
            print(f"Warning: Could not run PDFix validation: {e}")
            pac_report = None
    
    # Prepare summary
    summary = {
        "input_path": input_path,
        "output_path": final_pdf_path,
        "suggestions_found": len(suggestions),
        "suggestions_accepted": len(accepted_suggestions),
        "pac_passed": pac_report.passed if pac_report else None,
        "pac_errors": len(pac_report.errors) if pac_report else None,
        "pac_warnings": len(pac_report.warnings) if pac_report else None,
        "validation_passed": validation_result.get('passed', False),
        "validation_score": validation_result.get('score', 0.0),
        "needs_ocr": needs_ocr,
    }
    
    return {
        "output_path": final_pdf_path,
        "suggestions": suggestions,
        "accepted_suggestions": accepted_suggestions,
        "pac_report": pac_report,
        "summary": summary,
    }


def convert_with_step_by_step_api(
    input_path: str,
    openai_api_key: Optional[str] = None,
    output_path: Optional[str] = None,
) -> Dict:
    """
    Step-by-step API for document conversion.
    
    This provides more control over each step of the conversion process.
    
    Args:
        input_path: Path to input document
        openai_api_key: OpenAI API key
        output_path: Optional output path
    
    Returns:
        Dictionary with intermediate results
    """
    # Get API key
    if not openai_api_key:
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            raise ValueError("OpenAI API key required")
    
    # Step 1: Load document
    doc = load_document(input_path)
    
    # Step 2: Convert to PDF
    if output_path is None:
        output_path = str(Path(input_path).with_suffix('.pdf'))
    pdf_path = convert_to_pdf(input_path, output_path)
    
    # Step 3: Analyze accessibility
    suggestions = analyze_accessibility(pdf_path, openai_api_key)
    
    # Step 4: Review suggestions (non-interactive by default in step-by-step)
    reviewer = InteractiveReviewer(interactive=False)
    accepted_suggestions = reviewer.review_suggestions(suggestions)
    
    # Step 5: Apply suggestions
    enhanced_pdf_path = enhance_pdf_accessibility(
        pdf_path,
        suggestions=accepted_suggestions,
        output_path=output_path
    )
    
    # Step 6: Run PDFix validation
    pac_report = run_pdfix_validation(enhanced_pdf_path)
    
    return {
        "document": doc,
        "pdf_path": pdf_path,
        "enhanced_pdf_path": enhanced_pdf_path,
        "suggestions": suggestions,
        "accepted_suggestions": accepted_suggestions,
        "pac_report": pac_report,
    }

