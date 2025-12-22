"""
Two-step process: Analyze first, then review suggestions before applying.
This addresses the user's requirement to see where changes can be applied.
"""

from flask import request, jsonify
from pathlib import Path
from docs2pdf.ai_analyzer import analyze_accessibility
from docs2pdf.accessibility import enhance_pdf_accessibility
from docs2pdf.env_config import get_openai_api_key

# Store intermediate results (in production, use Redis or database)
analysis_cache = {}

def register_two_step_routes(app_instance):
    """Register two-step routes with the Flask app."""
    app = app_instance
    
    @app.route('/api/analyze/<upload_id>', methods=['POST'])
    def analyze_document(upload_id):
        """Step 1: Analyze document and return suggestions without applying them."""
        try:
            # Get the uploaded file path
            upload_path = app.config['UPLOAD_FOLDER'] / f"{upload_id}.pdf"
            if not upload_path.exists():
                # Try other extensions
                for ext in ['.docx', '.pptx', '.jpg', '.png', '.tiff', '.doc', '.ppt']:
                    test_path = app.config['UPLOAD_FOLDER'] / f"{upload_id}{ext}"
                    if test_path.exists():
                        upload_path = test_path
                        break
                else:
                    return jsonify({'error': 'Uploaded file not found'}), 404
            
            # Get OpenAI API key
            openai_api_key = get_openai_api_key()
            if not openai_api_key:
                return jsonify({'error': 'OpenAI API key not found'}), 500
            
            # Analyze document
            suggestions = analyze_accessibility(str(upload_path), openai_api_key)
            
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
            
            # Store in cache for later use
            analysis_cache[upload_id] = {
                'upload_path': str(upload_path),
                'suggestions': suggestions,
                'suggestions_data': suggestions_data
            }
            
            return jsonify({
                'success': True,
                'suggestions': suggestions_data,
                'count': len(suggestions_data)
            }), 200
            
        except Exception as e:
            import traceback
            return jsonify({'error': f'Analysis failed: {str(e)}', 'traceback': traceback.format_exc()}), 500
    
    @app.route('/api/apply/<upload_id>', methods=['POST'])
    def apply_suggestions(upload_id):
        """Step 2: Apply selected suggestions to the document."""
        try:
            data = request.get_json()
            accepted_ids = set(data.get('accepted_ids', []))
            
            # Get cached analysis
            if upload_id not in analysis_cache:
                return jsonify({'error': 'Analysis not found. Please analyze first.'}), 404
            
            cache_entry = analysis_cache[upload_id]
            all_suggestions = cache_entry['suggestions']
            upload_path = cache_entry['upload_path']
            
            # Filter to only accepted suggestions
            accepted_suggestions = [
                s for s in all_suggestions
                if s.element_id in accepted_ids
            ]
            
            # Determine output path
            output_path = app.config['OUTPUT_FOLDER'] / f"{upload_id}.pdf"
            
            # Apply suggestions
            from docs2pdf.pdf_ocr import is_scanned_pdf, make_pdf_searchable
            from docs2pdf.validator import validate_pdf_requirements
            
            # Check if PDF needs OCR
            processed_path = upload_path
            needs_ocr = is_scanned_pdf(str(upload_path))
            if needs_ocr:
                # Make searchable
                processed_path = make_pdf_searchable(str(upload_path), str(output_path))
            else:
                # Copy original to output if not scanned
                import shutil
                import os
                os.makedirs(os.path.dirname(str(output_path)), exist_ok=True)
                shutil.copy(str(upload_path), str(output_path))
                processed_path = str(output_path)
            
            # Enhance PDF with accepted suggestions
            enhanced_path = enhance_pdf_accessibility(
                processed_path,
                suggestions=accepted_suggestions if accepted_suggestions else None,
                output_path=str(output_path)
            )
            
            # Validate
            validation_result = validate_pdf_requirements(str(output_path))
            
            return jsonify({
                'success': True,
                'output_path': str(output_path),
                'applied_count': len(accepted_suggestions),
                'validation': {
                    'passed': validation_result.get('passed', False),
                    'score': validation_result.get('score', 0.0)
                }
            }), 200
            
        except Exception as e:
            import traceback
            return jsonify({'error': f'Application failed: {str(e)}', 'traceback': traceback.format_exc()}), 500
