"""Example usage scripts for Docs2PDF."""

# Example 1: Convert a single document
def example_single_document():
    """Convert a single document to accessible PDF."""
    from docs2pdf import convert_to_accessible_pdf
    import os
    
    result = convert_to_accessible_pdf(
        input_path="sample_document.docx",
        output_path="sample_accessible.pdf",
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        interactive=False,  # Set to True to review suggestions
        run_pac=True,
    )
    
    print(f"✓ Output: {result['output_path']}")
    print(f"✓ Validation passed: {result['summary']['validation_passed']}")
    print(f"✓ Suggestions applied: {result['summary']['suggestions_accepted']}")
    
    if not result['summary']['validation_passed']:
        print("\nValidation errors:")
        validation = result.get('validation', {})
        for error in validation.get('errors', []):
            print(f"  - {error.description}")


# Example 2: Batch processing
def example_batch_processing():
    """Process multiple documents in batch."""
    from docs2pdf import process_batch, BatchProcessor
    from pathlib import Path
    import os
    
    # Get list of files
    input_dir = Path("input_documents")
    files = (
        list(input_dir.glob("*.pdf")) +
        list(input_dir.glob("*.docx")) +
        list(input_dir.glob("*.pptx"))
    )
    
    # Process batch
    results = process_batch(
        input_files=[str(f) for f in files],
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        output_dir="accessible_output",
        interactive=False,  # Auto-mode for batch
        run_pac=True,
    )
    
    # Print summary
    print(f"\nBatch Results:")
    print(f"  Total: {results['total']}")
    print(f"  Processed: {results['processed']}")
    print(f"  Passed: {results['passed']}")
    print(f"  Failed: {results['failed']}")
    print(f"  Success rate: {results['success_rate']:.1%}")
    
    # Save detailed results
    processor = BatchProcessor(openai_api_key=os.getenv("OPENAI_API_KEY"))
    processor.save_results(results, "batch_results.json")
    report = processor.generate_report(results)
    print("\n" + report)


# Example 3: Validate existing PDF
def example_validate_pdf():
    """Validate an existing PDF against requirements."""
    from docs2pdf import validate_pdf_requirements
    
    validation = validate_pdf_requirements(
        pdf_path="existing_document.pdf",
        is_form=False,  # Set to True if it's a form
        require_bookmarks=True,
    )
    
    print(f"Validation: {'PASS' if validation['passed'] else 'FAIL'}")
    print(f"Score: {validation['score']:.1%}")
    
    if validation['errors']:
        print("\nErrors:")
        for error in validation['errors']:
            print(f"  - {error.description}")
    
    if validation['warnings']:
        print("\nWarnings:")
        for warning in validation['warnings']:
            print(f"  - {warning.description}")


# Example 4: OCR scanned PDF
def example_ocr_pdf():
    """Make a scanned PDF searchable."""
    from docs2pdf import is_scanned_pdf, make_pdf_searchable
    
    pdf_path = "scanned_document.pdf"
    
    if is_scanned_pdf(pdf_path):
        print("PDF is scanned, running OCR...")
        searchable_pdf = make_pdf_searchable(
            pdf_path,
            output_path="scanned_searchable.pdf"
        )
        print(f"✓ Created searchable PDF: {searchable_pdf}")
    else:
        print("PDF is already searchable")


if __name__ == "__main__":
    print("Docs2PDF Usage Examples")
    print("="*60)
    print("\nUncomment the example you want to run:")
    print("\n# Example 1: Single document")
    print("# example_single_document()")
    print("\n# Example 2: Batch processing")
    print("# example_batch_processing()")
    print("\n# Example 3: Validate PDF")
    print("# example_validate_pdf()")
    print("\n# Example 4: OCR scanned PDF")
    print("# example_ocr_pdf()")

