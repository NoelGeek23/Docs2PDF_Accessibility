"""
Flask web application for Docs2PDF accessibility converter.
"""

import os
import uuid
import tempfile
import shutil
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file, session
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

from docs2pdf.ai_analyzer import analyze_accessibility
from docs2pdf.accessibility import enhance_pdf_accessibility
from docs2pdf.converter import convert_to_pdf
from docs2pdf.env_config import get_openai_api_key
from docs2pdf.pdf_ocr import is_scanned_pdf, make_pdf_searchable
from docs2pdf.validator import validate_pdf_requirements
from pdf2image import convert_from_path

app = Flask(__name__, template_folder='templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100 MB max file size
app.config['UPLOAD_FOLDER'] = Path(tempfile.gettempdir()) / 'docs2pdf_uploads'
app.config['OUTPUT_FOLDER'] = Path(tempfile.gettempdir()) / 'docs2pdf_outputs'

# Create upload and output directories
app.config['UPLOAD_FOLDER'].mkdir(parents=True, exist_ok=True)
app.config['OUTPUT_FOLDER'].mkdir(parents=True, exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    'pdf', 'docx', 'pptx', 'doc', 'ppt',
    'jpg', 'jpeg', 'png', 'tiff', 'tif', 'bmp'
}

# Store analysis results for review
analysis_cache = {}

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def cleanup_old_files(max_age_hours=24):
    """Clean up files older than max_age_hours."""
    import time
    current_time = time.time()
    cutoff_time = current_time - (max_age_hours * 3600)
    
    for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER']]:
        if folder.exists():
            for file_path in folder.iterdir():
                try:
                    if file_path.stat().st_mtime < cutoff_time:
                        file_path.unlink()
                except (OSError, FileNotFoundError):
                    pass

@app.route('/')
def index():
    """Main upload page."""
    cleanup_old_files()
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analyze document."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Generate unique ID
        upload_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        file_ext = Path(filename).suffix
        
        # Save uploaded file
        upload_path = app.config['UPLOAD_FOLDER'] / f"{upload_id}{file_ext}"
        file.save(str(upload_path))
        
        # Get OpenAI API key
        openai_api_key = get_openai_api_key()
        if not openai_api_key:
            return jsonify({
                'error': 'OpenAI API key not found. Please set OPENAI_API_KEY environment variable or add it to .env file.'
            }), 500
        
        # Convert to PDF if needed
        if file_ext.lower() != '.pdf':
            pdf_path = app.config['UPLOAD_FOLDER'] / f"{upload_id}.pdf"
            try:
                convert_to_pdf(str(upload_path), str(pdf_path))
                upload_path = pdf_path
            except Exception as e:
                return jsonify({'error': f'Conversion failed: {str(e)}'}), 500
        else:
            # Ensure it's a PDF file
            pdf_path = upload_path
        
        # Analyze document
        import sys
        import io
        from contextlib import redirect_stdout, redirect_stderr
        
        # Capture all output for debugging
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        try:
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                suggestions = analyze_accessibility(str(pdf_path), openai_api_key)
            
            # Get captured output
            captured_output = stdout_capture.getvalue() + stderr_capture.getvalue()
            
            # Log to console for debugging
            print(f"\n=== AI Analysis Debug Output ===")
            print(captured_output)
            print(f"=== Found {len(suggestions)} suggestions ===\n")
            
        except Exception as e:
            import traceback
            error_traceback = traceback.format_exc()
            captured_output = stdout_capture.getvalue() + stderr_capture.getvalue()
            
            # Log full error
            print(f"\n=== AI Analysis Error ===")
            print(f"Error: {str(e)}")
            print(f"Traceback: {error_traceback}")
            print(f"Captured output: {captured_output}")
            print("========================\n")
            
            return jsonify({
                'error': f'Analysis failed: {str(e)}',
                'traceback': error_traceback,
                'captured_output': captured_output
            }), 500
        
        # Convert PDF to images for preview (first page only for now)
        preview_image_path = None
        try:
            images = convert_from_path(str(pdf_path), dpi=150, first_page=1, last_page=1)
            if images:
                preview_dir = app.config['OUTPUT_FOLDER'] / 'previews'
                preview_dir.mkdir(exist_ok=True)
                preview_image_path = preview_dir / f"{upload_id}_preview.png"
                images[0].save(str(preview_image_path), 'PNG')
        except Exception as e:
            print(f"Warning: Could not create preview image: {e}")
        
        # Serialize suggestions
        suggestions_data = []
        for suggestion in suggestions:
            suggestion_dict = {
                'type': suggestion.suggestion_type.value if hasattr(suggestion.suggestion_type, 'value') else str(suggestion.suggestion_type),
                'element_id': suggestion.element_id,
                'description': suggestion.description,
                'confidence': suggestion.confidence,
            }
            
            # Add type-specific data
            if hasattr(suggestion, 'text'):
                suggestion_dict['text'] = suggestion.text
            if hasattr(suggestion, 'level'):
                suggestion_dict['level'] = suggestion.level
            if hasattr(suggestion, 'position'):
                suggestion_dict['position'] = suggestion.position
            if hasattr(suggestion, 'image_id'):
                suggestion_dict['image_id'] = suggestion.image_id
            if hasattr(suggestion, 'suggested_alt_text'):
                suggestion_dict['alt_text'] = suggestion.suggested_alt_text
            if hasattr(suggestion, 'boundaries'):
                suggestion_dict['boundaries'] = suggestion.boundaries
            
            suggestions_data.append(suggestion_dict)
        
        # Store in cache
        analysis_cache[upload_id] = {
            'pdf_path': str(pdf_path),
            'suggestions': suggestions,
            'suggestions_data': suggestions_data,
            'preview_image': str(preview_image_path) if preview_image_path else None
        }
        
        response_data = {
            'success': True,
            'upload_id': upload_id,
            'suggestions': suggestions_data,
            'suggestions_count': len(suggestions_data),
            'preview_image': f'/preview/{upload_id}' if preview_image_path else None
        }
        
        # If no suggestions found, include debug info
        if len(suggestions_data) == 0:
            # Try to diagnose the issue
            diagnostics = {
                'pdf_file_exists': Path(pdf_path).exists(),
                'pdf_file_size': Path(pdf_path).stat().st_size if Path(pdf_path).exists() else 0,
            }
            
            # Check text extraction
            try:
                from pypdf import PdfReader
                reader = PdfReader(pdf_path)
                text_content = ""
                for page in reader.pages[:3]:
                    text_content += page.extract_text()
                diagnostics['extractable_text_length'] = len(text_content)
                diagnostics['has_text'] = len(text_content) > 0
            except Exception as e:
                diagnostics['text_extraction_error'] = str(e)
            
            # Check poppler
            try:
                from pdf2image import convert_from_path
                test_images = convert_from_path(str(pdf_path), dpi=150, first_page=1, last_page=1)
                diagnostics['poppler_works'] = True
                diagnostics['test_pages'] = len(test_images)
            except Exception as e:
                diagnostics['poppler_works'] = False
                diagnostics['poppler_error'] = str(e)
            
            response_data['debug_info'] = {
                'message': 'No suggestions found',
                'captured_output': captured_output,
                'diagnostics': diagnostics,
                'possible_reasons': [
                    'PDF-to-image conversion failed (poppler not installed)',
                    'PDF has no extractable text',
                    'AI API errors (check API key and credits)',
                    'Document is already well-structured'
                ]
            }
        
        return jsonify(response_data), 200
            
    except RequestEntityTooLarge:
        return jsonify({'error': 'File too large. Maximum size is 100 MB.'}), 413
    except Exception as e:
        import traceback
        return jsonify({
            'error': f'Upload failed: {str(e)}',
            'traceback': traceback.format_exc()
        }), 500

@app.route('/preview/<upload_id>')
def get_preview(upload_id):
    """Get preview image of the PDF."""
    preview_path = app.config['OUTPUT_FOLDER'] / 'previews' / f"{upload_id}_preview.png"
    if preview_path.exists():
        return send_file(str(preview_path), mimetype='image/png')
    return jsonify({'error': 'Preview not found'}), 404

@app.route('/review/<upload_id>')
def review_page(upload_id):
    """Review suggestions with visual preview."""
    if upload_id not in analysis_cache:
        return jsonify({'error': 'Analysis not found'}), 404
    return render_template('review.html', upload_id=upload_id)

@app.route('/api/apply/<upload_id>', methods=['POST'])
def apply_suggestions(upload_id):
    """Apply selected suggestions to the document."""
    try:
        if upload_id not in analysis_cache:
            return jsonify({'error': 'Analysis not found'}), 404
        
        data = request.get_json()
        accepted_ids = set(data.get('accepted_ids', []))
        
        cache_entry = analysis_cache[upload_id]
        all_suggestions = cache_entry['suggestions']
        pdf_path = cache_entry['pdf_path']
        
        # Filter to only accepted suggestions
        accepted_suggestions = [
            s for s in all_suggestions
            if s.element_id in accepted_ids
        ]
        
        # Determine output path
        output_path = app.config['OUTPUT_FOLDER'] / f"{upload_id}.pdf"
        
        # Check if PDF needs OCR
        needs_ocr = is_scanned_pdf(pdf_path)
        if needs_ocr:
            processed_path = make_pdf_searchable(pdf_path, str(output_path))
        else:
            # Copy original to output
            import shutil
            shutil.copy(pdf_path, str(output_path))
            processed_path = str(output_path)
        
        # Enhance PDF with accepted suggestions
        enhanced_path = enhance_pdf_accessibility(
            processed_path,
            suggestions=accepted_suggestions if accepted_suggestions else None,
            output_path=str(output_path)
        )
        
        # Validate
        validation_result = validate_pdf_requirements(str(output_path))
        
        # Update cache with final output path
        if upload_id in analysis_cache:
            analysis_cache[upload_id]['final_output_path'] = str(output_path)
        
        return jsonify({
            'success': True,
            'output_path': str(output_path),
            'upload_id': upload_id,
            'applied_count': len(accepted_suggestions),
            'validation': {
                'passed': validation_result.get('passed', False),
                'score': validation_result.get('score', 0.0),
                'errors': len(validation_result.get('errors', [])) if validation_result.get('errors') else 0
            },
            'download_url': f'/download/{upload_id}'
        }), 200
        
    except Exception as e:
        import traceback
        return jsonify({
            'error': f'Application failed: {str(e)}',
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/suggestions/<upload_id>')
def get_suggestions(upload_id):
    """Get suggestions for an upload."""
    if upload_id not in analysis_cache:
        return jsonify({'error': 'Analysis not found'}), 404
    
    cache_entry = analysis_cache[upload_id]
    return jsonify({
        'success': True,
        'suggestions': cache_entry['suggestions_data'],
        'preview_image': f'/preview/{upload_id}' if cache_entry.get('preview_image') else None
    }), 200

@app.route('/download/<upload_id>')
def download_file(upload_id):
    """Download the processed PDF file."""
    output_path = app.config['OUTPUT_FOLDER'] / f"{upload_id}.pdf"
    
    if not output_path.exists():
        return jsonify({'error': 'File not found. It may have expired.'}), 404
    
    output_filename = request.args.get('filename', 'accessible.pdf')
    
    try:
        if not output_path.is_file():
            return jsonify({'error': 'File not found or is not a file'}), 404
        
        file_size = output_path.stat().st_size
        if file_size == 0:
            return jsonify({'error': 'PDF file is empty'}), 500
        
        return send_file(
            str(output_path),
            as_attachment=True,
            download_name=output_filename,
            mimetype='application/pdf',
            conditional=True
        )
    except Exception as e:
        return jsonify({'error': f'Error serving file: {str(e)}'}), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error."""
    return jsonify({'error': 'File too large. Maximum size is 100 MB.'}), 413

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    print(f"Starting Docs2PDF web interface on http://localhost:{port}")
    print(f"Upload folder: {app.config['UPLOAD_FOLDER']}")
    print(f"Output folder: {app.config['OUTPUT_FOLDER']}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
