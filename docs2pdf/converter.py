"""Document conversion to PDF."""

import os
from pathlib import Path
from typing import Union, List, Optional
from io import BytesIO

try:
    from docx import Document as DocxDocument
    from pptx import Presentation
except ImportError:
    DocxDocument = None
    Presentation = None

from PIL import Image
import pytesseract
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from pypdf import PdfWriter, PdfReader

# Configure pytesseract path if Tesseract is not in PATH
# Uncomment and set the path if needed:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


def detect_file_type(file_path: str) -> str:
    """Detect the type of document based on file extension."""
    ext = Path(file_path).suffix.lower()
    ext_to_type = {
        '.docx': 'word',
        '.pptx': 'powerpoint',
        '.xlsx': 'excel',
        '.jpg': 'image',
        '.jpeg': 'image',
        '.png': 'image',
        '.tiff': 'image',
        '.tif': 'image',
        '.pdf': 'pdf',
    }
    return ext_to_type.get(ext, 'unknown')


def convert_word_to_pdf(docx_path: str, output_path: Optional[str] = None) -> str:
    """Convert a Word document to PDF."""
    if DocxDocument is None:
        raise ImportError("python-docx is required for Word document conversion")
    
    doc = DocxDocument(docx_path)
    
    if output_path is None:
        output_path = str(Path(docx_path).with_suffix('.pdf'))
    
    # Create PDF using reportlab
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    y_position = height - 50
    line_height = 14
    margin = 50
    
    for para in doc.paragraphs:
        if para.text.strip():
            # Basic text extraction and formatting
            text = para.text
            style = para.style.name.lower()
            
            # Determine font size based on style
            if 'heading' in style or 'title' in style:
                font_size = 16
            elif 'heading 1' in style:
                font_size = 18
            elif 'heading 2' in style:
                font_size = 16
            else:
                font_size = 12
            
            # Check if we need a new page
            if y_position < 50:
                c.showPage()
                y_position = height - 50
            
            c.setFont("Helvetica", font_size)
            # Simple text wrapping
            words = text.split()
            line = ""
            for word in words:
                test_line = line + word + " "
                if c.stringWidth(test_line, "Helvetica", font_size) > (width - 2 * margin):
                    if line:
                        c.drawString(margin, y_position, line)
                        y_position -= line_height
                        if y_position < 50:
                            c.showPage()
                            y_position = height - 50
                    line = word + " "
                else:
                    line = test_line
            if line:
                c.drawString(margin, y_position, line)
                y_position -= line_height * 1.5
    
    c.save()
    return output_path


def convert_powerpoint_to_pdf(pptx_path: str, output_path: Optional[str] = None) -> str:
    """Convert a PowerPoint presentation to PDF."""
    if Presentation is None:
        raise ImportError("python-pptx is required for PowerPoint conversion")
    
    prs = Presentation(pptx_path)
    
    if output_path is None:
        output_path = str(Path(pptx_path).with_suffix('.pdf'))
    
    # Create PDF using reportlab
    c = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    
    for slide_num, slide in enumerate(prs.slides):
        if slide_num > 0:
            c.showPage()
        
        y_position = height - 100
        margin = 50
        
        # Extract text from all shapes
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                text = shape.text
                # Determine if it's a title (usually first text box)
                if slide_num == 0 or y_position > height - 150:
                    font_size = 20
                else:
                    font_size = 12
                
                c.setFont("Helvetica-Bold" if font_size > 14 else "Helvetica", font_size)
                
                # Simple text handling
                lines = text.split('\n')
                for line in lines[:10]:  # Limit lines per shape
                    if y_position < 50:
                        break
                    if line.strip():
                        c.drawString(margin, y_position, line[:80])  # Limit line length
                        y_position -= 20
    
    c.save()
    return output_path


def convert_image_to_pdf(image_path: str, output_path: Optional[str] = None, use_ocr: bool = True) -> str:
    """Convert an image to PDF with optional OCR."""
    if output_path is None:
        output_path = str(Path(image_path).with_suffix('.pdf'))
    
    img = Image.open(image_path)
    
    # Convert image to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Get image dimensions
    img_width, img_height = img.size
    
    # Create PDF with image
    c = canvas.Canvas(output_path, pagesize=(img_width, img_height))
    
    # Draw image
    img_reader = ImageReader(img)
    c.drawImage(img_reader, 0, 0, width=img_width, height=img_height)
    
    # If OCR is enabled, extract text and add as invisible layer
    if use_ocr:
        try:
            ocr_text = pytesseract.image_to_string(img)
            if ocr_text.strip():
                # Store OCR text in PDF metadata (will be used for accessibility)
                c.setSubject(f"OCR Text: {ocr_text[:500]}")  # Store first 500 chars
        except Exception as e:
            print(f"OCR warning: {e}")
    
    c.save()
    return output_path


def convert_to_pdf(input_path: str, output_path: Optional[str] = None, use_ocr: bool = True) -> str:
    """
    Convert various document types to PDF.
    
    Args:
        input_path: Path to input document
        output_path: Optional output path (defaults to input path with .pdf extension)
        use_ocr: Whether to use OCR for images (default: True)
    
    Returns:
        Path to generated PDF
    """
    file_type = detect_file_type(input_path)
    
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file not found: {input_path}")
    
    if output_path is None:
        output_path = str(Path(input_path).with_suffix('.pdf'))
    
    if file_type == 'word':
        return convert_word_to_pdf(input_path, output_path)
    elif file_type == 'powerpoint':
        return convert_powerpoint_to_pdf(input_path, output_path)
    elif file_type == 'image':
        return convert_image_to_pdf(input_path, output_path, use_ocr)
    elif file_type == 'pdf':
        # If already PDF, just copy or return path
        if output_path != input_path:
            import shutil
            shutil.copy(input_path, output_path)
        return output_path
    else:
        raise ValueError(f"Unsupported file type: {file_type}")


def load_document(input_path: str) -> dict:
    """
    Load and parse a document into a structured format.
    
    Returns:
        Dictionary with document structure information
    """
    file_type = detect_file_type(input_path)
    
    doc_info = {
        'path': input_path,
        'type': file_type,
        'pages': [],
        'metadata': {},
    }
    
    if file_type == 'word' and DocxDocument:
        doc = DocxDocument(input_path)
        doc_info['metadata'] = {
            'title': doc.core_properties.title or Path(input_path).stem,
            'author': doc.core_properties.author or '',
        }
        # Extract paragraphs with styling info
        for para in doc.paragraphs:
            if para.text.strip():
                doc_info['pages'].append({
                    'text': para.text,
                    'style': para.style.name,
                    'is_heading': 'heading' in para.style.name.lower(),
                })
    
    elif file_type == 'powerpoint' and Presentation:
        prs = Presentation(input_path)
        doc_info['metadata'] = {
            'title': prs.core_properties.title or Path(input_path).stem,
            'author': prs.core_properties.author or '',
        }
        # Extract slides
        for slide in prs.slides:
            slide_content = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_content.append(shape.text)
            doc_info['pages'].append({
                'text': '\n'.join(slide_content),
                'slide_number': len(doc_info['pages']) + 1,
            })
    
    elif file_type == 'image':
        img = Image.open(input_path)
        doc_info['metadata'] = {
            'title': Path(input_path).stem,
        }
        # Try OCR if available
        try:
            ocr_text = pytesseract.image_to_string(img)
            doc_info['pages'].append({'text': ocr_text, 'is_ocr': True})
        except Exception:
            doc_info['pages'].append({'text': '', 'is_ocr': False})
    
    return doc_info

