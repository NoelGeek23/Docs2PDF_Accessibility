"""Batch processing for multiple PDF documents."""

import os
from pathlib import Path
from typing import List, Dict, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from datetime import datetime

from docs2pdf.main import convert_to_accessible_pdf
from docs2pdf.validator import validate_pdf_requirements
from docs2pdf.pdf_ocr import is_scanned_pdf, make_pdf_searchable
from docs2pdf.models import PACReport


class BatchProcessor:
    """Process multiple documents in batch."""
    
    def __init__(
        self,
        openai_api_key: Optional[str] = None,
        pac_jar_path: Optional[str] = None,
        output_dir: Optional[str] = None,
        max_workers: int = 4
    ):
        """
        Initialize batch processor.
        
        Args:
            openai_api_key: OpenAI API key
            pac_jar_path: Path to PDFix validator jar file
            output_dir: Directory for output files (defaults to input directory)
            max_workers: Maximum number of parallel workers
        """
        self.openai_api_key = openai_api_key
        self.pac_jar_path = pac_jar_path
        self.output_dir = output_dir
        self.max_workers = max_workers
    
    def process_batch(
        self,
        input_files: List[str],
        interactive: bool = False,
        run_pac: bool = True,
        require_bookmarks: bool = True,
        progress_callback: Optional[Callable[[str, Dict], None]] = None
    ) -> Dict:
        """
        Process a batch of documents.
        
        Args:
            input_files: List of input file paths
            interactive: Whether to interactively review suggestions (default: False for batch)
            run_pac: Whether to run PAC tests (default: True)
            require_bookmarks: Whether to require bookmarks for large documents (default: True)
            progress_callback: Optional callback function (file_path, result_dict)
        
        Returns:
            Dictionary with batch processing results
        """
        results = {
            'total': len(input_files),
            'processed': 0,
            'passed': 0,
            'failed': 0,
            'files': [],
            'errors': [],
            'start_time': datetime.now().isoformat(),
        }
        
        # Process files (sequentially for now to avoid API rate limits)
        # Can be parallelized with proper rate limiting
        for file_path in input_files:
            try:
                result = self._process_single_file(
                    file_path,
                    interactive=interactive,
                    run_pac=run_pac,
                    require_bookmarks=require_bookmarks
                )
                
                results['processed'] += 1
                if result.get('validation', {}).get('passed', False):
                    results['passed'] += 1
                else:
                    results['failed'] += 1
                
                results['files'].append(result)
                
                if progress_callback:
                    progress_callback(file_path, result)
                
            except Exception as e:
                results['failed'] += 1
                error_result = {
                    'input_path': file_path,
                    'error': str(e),
                    'processed': False,
                }
                results['files'].append(error_result)
                results['errors'].append({
                    'file': file_path,
                    'error': str(e)
                })
        
        results['end_time'] = datetime.now().isoformat()
        results['success_rate'] = results['passed'] / results['total'] if results['total'] > 0 else 0.0
        
        return results
    
    def _process_single_file(
        self,
        input_path: str,
        interactive: bool = False,
        run_pac: bool = True,
        require_bookmarks: bool = True
    ) -> Dict:
        """Process a single file."""
        input_path_obj = Path(input_path)
        
        # Determine output path
        if self.output_dir:
            output_path = Path(self.output_dir) / f"{input_path_obj.stem}_accessible.pdf"
        else:
            output_path = input_path_obj.parent / f"{input_path_obj.stem}_accessible.pdf"
        
        # Check if this is a form
        is_form = self._is_form(input_path)
        
        # Convert to accessible PDF
        conversion_result = convert_to_accessible_pdf(
            input_path=str(input_path),
            output_path=str(output_path),
            openai_api_key=self.openai_api_key,
            interactive=interactive,
            run_pac=run_pac,
            pac_jar_path=self.pac_jar_path,
        )
        
        # Validate requirements
        validation_result = validate_pdf_requirements(
            str(output_path),
            is_form=is_form,
            require_bookmarks=require_bookmarks
        )
        
        # Check if scanned PDF needs OCR
        needs_ocr = is_scanned_pdf(str(output_path)) if Path(output_path).exists() else False
        if needs_ocr:
            # Make it searchable
            make_pdf_searchable(str(output_path), str(output_path))
        
        return {
            'input_path': str(input_path),
            'output_path': str(output_path),
            'is_form': is_form,
            'conversion': conversion_result.get('summary', {}),
            'validation': validation_result,
            'pac_report': conversion_result.get('pac_report'),
            'processed': True,
            'needs_ocr': needs_ocr,
        }
    
    def _is_form(self, file_path: str) -> bool:
        """Determine if a file is a form based on name patterns."""
        file_name = Path(file_path).name.lower()
        form_indicators = ['form', 'application', 'request', 'registration']
        return any(indicator in file_name for indicator in form_indicators)
    
    def save_results(self, results: Dict, output_file: str):
        """Save batch processing results to a JSON file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
    
    def generate_report(self, results: Dict) -> str:
        """Generate a text report from batch processing results."""
        report_lines = [
            "=" * 60,
            "Batch Processing Report",
            "=" * 60,
            f"Total files: {results['total']}",
            f"Processed: {results['processed']}",
            f"Passed validation: {results['passed']}",
            f"Failed validation: {results['failed']}",
            f"Success rate: {results['success_rate']:.1%}",
            f"Start time: {results['start_time']}",
            f"End time: {results['end_time']}",
            "",
            "File Details:",
            "-" * 60,
        ]
        
        for file_result in results['files']:
            if file_result.get('processed'):
                status = "✓ PASSED" if file_result.get('validation', {}).get('passed') else "✗ FAILED"
                report_lines.append(f"{status}: {Path(file_result['input_path']).name}")
                if not file_result.get('validation', {}).get('passed'):
                    errors = file_result.get('validation', {}).get('errors', [])
                    for error in errors[:3]:  # Show first 3 errors
                        report_lines.append(f"  - {error.get('description', 'Unknown error')}")
            else:
                report_lines.append(f"✗ ERROR: {Path(file_result['input_path']).name}")
                report_lines.append(f"  - {file_result.get('error', 'Unknown error')}")
        
        if results.get('errors'):
            report_lines.extend([
                "",
                "Errors:",
                "-" * 60,
            ])
            for error in results['errors']:
                report_lines.append(f"{error['file']}: {error['error']}")
        
        return "\n".join(report_lines)


def process_batch(
    input_files: List[str],
    openai_api_key: Optional[str] = None,
    output_dir: Optional[str] = None,
    interactive: bool = False,
    run_pac: bool = True,
    pac_jar_path: Optional[str] = None
) -> Dict:
    """
    Process a batch of documents to accessible PDFs.
    
    Args:
        input_files: List of input file paths
        openai_api_key: OpenAI API key
        output_dir: Output directory for processed files
        interactive: Whether to interactively review (default: False for batch)
        run_pac: Whether to run PAC tests (default: True)
        pac_jar_path: Path to PDFix validator jar file
    
    Returns:
        Dictionary with batch processing results
    """
    processor = BatchProcessor(
        openai_api_key=openai_api_key,
        pac_jar_path=pac_jar_path,
        output_dir=output_dir
    )
    
    return processor.process_batch(
        input_files=input_files,
        interactive=interactive,
        run_pac=run_pac
    )

