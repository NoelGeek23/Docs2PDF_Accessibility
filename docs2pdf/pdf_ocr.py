"""OCR support for scanned PDFs to make them searchable."""

import os
from pathlib import Path
from typing import Optional
import tempfile

try:
    from pdf2image import convert_from_path
    import pytesseract
    from PIL import Image
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.utils import ImageReader
except ImportError:
    convert_from_path = None
    pytesseract = None
    Image = None
    PdfReader = None
    PdfWriter = None
    canvas = None
    ImageReader = None


def is_scanned_pdf(pdf_path: str) -> bool:
    """
    Check if a PDF is a scanned document (images only, no searchable text).
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        True if PDF appears to be scanned images only
    """
    if PdfReader is None:
        return False
    
    try:
        reader = PdfReader(pdf_path)
        
        # Check first few pages for text content
        text_content = ""
        for page_num in range(min(3, len(reader.pages))):
            try:
                text = reader.pages[page_num].extract_text()
                if text:
                    text_content += text
            except Exception:
                continue
        
        # If we have substantial text (>100 chars), it's likely searchable
        if len(text_content.strip()) > 100:
            return False
        
        # If very little or no text, assume it's scanned
        return len(text_content.strip()) < 50
        
    except Exception:
        return False


def ocr_pdf(pdf_path: str, output_path: Optional[str] = None, dpi: int = 300) -> str:
    """
    Convert a scanned PDF to a searchable PDF using OCR.
    
    Args:
        pdf_path: Path to input scanned PDF
        output_path: Optional output path (defaults to input path with _ocr suffix)
        dpi: DPI for image conversion (default: 300, higher = better quality but slower)
    
    Returns:
        Path to searchable PDF
    """
    if convert_from_path is None or pytesseract is None:
        raise ImportError("pdf2image and pytesseract are required for OCR functionality")
    
    if output_path is None:
        output_path = str(Path(pdf_path).parent / f"{Path(pdf_path).stem}_ocr.pdf")
    
    # Check if PDF is already searchable
    if not is_scanned_pdf(pdf_path):
        print(f"PDF appears to already be searchable: {pdf_path}")
        # Copy original if it's already searchable
        if output_path != pdf_path:
            import shutil
            shutil.copy(pdf_path, output_path)
        return output_path
    
    print(f"Processing scanned PDF with OCR: {pdf_path}")
    
    try:
        # Convert PDF pages to images
        images = convert_from_path(pdf_path, dpi=dpi)
        
        # Create new PDF with OCR text layer
        writer = PdfWriter()
        
        # Create a temporary directory for processed pages
        with tempfile.TemporaryDirectory() as temp_dir:
            ocr_pages = []
            
            for i, image in enumerate(images):
                print(f"  Processing page {i+1}/{len(images)}...")
                
                # Perform OCR
                ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
                ocr_text = pytesseract.image_to_string(image)
                
                # Create PDF page with image
                temp_page_path = os.path.join(temp_dir, f"page_{i}.pdf")
                page_width, page_height = image.size
                
                c = canvas.Canvas(temp_page_path, pagesize=(page_width, page_height))
                
                # Draw original image
                img_reader = ImageReader(image)
                c.drawImage(img_reader, 0, 0, width=page_width, height=page_height)
                
                # Add invisible text layer for OCR results
                # This makes the PDF searchable while keeping the original appearance
                c.saveState()
                c.setFillColorRGB(1, 1, 1, alpha=0.01)  # Nearly invisible text
                
                # Place OCR text at appropriate positions
                # Note: This is simplified - full implementation would place text at exact word positions
                y_pos = page_height - 50
                for line in ocr_text.split('\n')[:50]:  # Limit to first 50 lines
                    if line.strip() and y_pos > 50:
                        c.drawString(10, y_pos, line[:100])  # Limit line length
                        y_pos -= 20
                
                c.restoreState()
                c.save()
                
                # Read the created page and add to writer
                page_reader = PdfReader(temp_page_path)
                if page_reader.pages:
                    writer.add_page(page_reader.pages[0])
            
            # Save the OCR'd PDF
            with open(output_path, 'wb') as f:
                writer.write(f)
            
            print(f"OCR complete: {output_path}")
            return output_path
            
    except Exception as e:
        raise Exception(f"Error during OCR processing: {str(e)}")


def make_pdf_searchable(pdf_path: str, output_path: Optional[str] = None) -> str:
    """
    Make a PDF searchable by running OCR if needed.
    
    This is a convenience function that checks if OCR is needed and runs it.
    
    Args:
        pdf_path: Path to PDF file
        output_path: Optional output path
    
    Returns:
        Path to searchable PDF
    """
    if is_scanned_pdf(pdf_path):
        return ocr_pdf(pdf_path, output_path)
    else:
        # Already searchable, just return path or copy if different output
        if output_path and output_path != pdf_path:
            import shutil
            shutil.copy(pdf_path, output_path)
            return output_path
        return pdf_path

