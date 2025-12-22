"""AI-powered document analysis using OpenAI API."""

import base64
import json
from pathlib import Path
from typing import List, Dict, Optional, Any
import os

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

from pdf2image import convert_from_path
from pypdf import PdfReader
from docs2pdf.models import (
    AccessibilitySuggestion,
    HeadingSuggestion,
    TableSuggestion,
    AltTextSuggestion,
    ReadingOrderSuggestion,
    AccessibilityIssue,
    IssueSeverity,
)


class AIAnalyzer:
    """Analyze PDFs using OpenAI API for accessibility enhancements."""
    
    def __init__(self, api_key: str, model: str = "gpt-4o"):
        """
        Initialize AI analyzer.
        
        Args:
            api_key: OpenAI API key
            model: OpenAI model to use (default: gpt-4o for vision and text analysis)
        """
        if OpenAI is None:
            raise ImportError("openai package is required for AI analysis")
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64 for OpenAI API."""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def _pdf_to_images(self, pdf_path: str, dpi: int = 150) -> List[str]:
        """Convert PDF pages to images."""
        try:
            images = convert_from_path(pdf_path, dpi=dpi)
            image_paths = []
            temp_dir = Path(pdf_path).parent / "temp_images"
            temp_dir.mkdir(exist_ok=True)
            
            for i, image in enumerate(images):
                image_path = temp_dir / f"page_{i}.png"
                image.save(image_path, "PNG")
                image_paths.append(str(image_path))
            
            return image_paths
        except Exception as e:
            error_msg = str(e)
            # Check if it's a poppler/PDF2Image error
            if "poppler" in error_msg.lower() or "pdf2image" in error_msg.lower():
                print(f"Error: PDF-to-image conversion requires poppler. Install poppler: https://pdf2image.readthedocs.io/en/latest/installation.html")
                print(f"  Windows: Download from https://github.com/oschwartz10612/poppler-windows/releases/")
                print(f"  Error details: {error_msg}")
            else:
                print(f"Warning: Could not convert PDF to images: {error_msg}")
            return []
    
    def _get_pdf_text(self, pdf_path: str) -> str:
        """Extract text content from PDF."""
        try:
            reader = PdfReader(pdf_path)
            text_parts = []
            for page in reader.pages:
                text_parts.append(page.extract_text())
            return "\n\n".join(text_parts)
        except Exception as e:
            print(f"Warning: Could not extract PDF text: {e}")
            return ""
    
    def analyze_document_structure(self, pdf_path: str) -> List[AccessibilitySuggestion]:
        """Analyze document structure and infer logical organization."""
        pdf_text = self._get_pdf_text(pdf_path)
        image_paths = self._pdf_to_images(pdf_path)
        
        # If images fail, try text-based analysis only
        if not image_paths:
            print("Warning: PDF-to-image conversion failed, attempting text-based analysis only")
            text_based = self._analyze_from_text_only(pdf_path, pdf_text)
            # Return text-based suggestions (they will be combined with other methods)
            return text_based
        
        base64_image = self._encode_image(image_paths[0])
        
        prompt = """Analyze this PDF document and infer its logical structure. Identify:
1. Headings and their hierarchy (H1-H6)
2. Paragraphs
3. Tables and their boundaries
4. Images that need alt-text
5. Suggested reading order

Return a JSON object with the following structure:
{
    "headings": [{"text": "...", "level": 1-6, "position": {"x": 0, "y": 0, "width": 100, "height": 20}}],
    "tables": [{"boundaries": {"x": 0, "y": 0, "width": 200, "height": 100}, "rows": 3, "columns": 2, "has_header": true}],
    "images": [{"id": "img1", "needs_alt_text": true}],
    "reading_order": ["heading1", "para1", "table1"]
}"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}",
                                    "detail": "low"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=2000,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            suggestions = []
            
            # Convert to suggestion objects
            for heading in result.get("headings", []):
                suggestions.append(HeadingSuggestion(
                    element_id=f"heading_{len(suggestions)}",
                    text=heading.get("text", ""),
                    level=heading.get("level", 1),
                    position=heading.get("position", {}),
                    description=f"Heading level {heading.get('level', 1)} detected",
                    confidence=0.8
                ))
            
            for table in result.get("tables", []):
                suggestions.append(TableSuggestion(
                    element_id=f"table_{len([s for s in suggestions if isinstance(s, TableSuggestion)])}",
                    boundaries=table.get("boundaries", {}),
                    rows=table.get("rows", 0),
                    columns=table.get("columns", 0),
                    has_header=table.get("has_header", False),
                    description="Table detected",
                    confidence=0.8
                ))
            
            return suggestions
            
        except Exception as e:
            print(f"Error in AI analysis: {e}")
            return []
    
    def _analyze_from_text_only(self, pdf_path: str, pdf_text: str) -> List[AccessibilitySuggestion]:
        """Fallback: Analyze document using text only when image conversion fails."""
        if not pdf_text or len(pdf_text.strip()) < 10:
            print("Warning: No extractable text found in PDF")
            return []
        
        suggestions = []
        
        # Analyze text for headings (simple heuristic-based detection)
        lines = pdf_text.split('\n')
        for i, line in enumerate(lines[:50]):  # Analyze first 50 lines
            line_stripped = line.strip()
            if not line_stripped:
                continue
            
            # Simple heading detection: short lines, all caps, or lines followed by blank lines
            is_likely_heading = (
                len(line_stripped) < 100 and
                (line_stripped.isupper() or 
                 (i < len(lines) - 1 and not lines[i+1].strip()) or
                 line_stripped.endswith(':'))
            )
            
            if is_likely_heading:
                # Determine heading level (very basic heuristic)
                level = 1
                if line_stripped.isupper():
                    level = 1
                elif len(line_stripped) < 50:
                    level = 2
                else:
                    level = 3
                
                suggestions.append(HeadingSuggestion(
                    element_id=f"heading_text_{i}",
                    text=line_stripped,
                    level=level,
                    description=f"Text-based heading detection: H{level}",
                    confidence=0.6  # Lower confidence for text-only
                ))
        
        return suggestions
    
    def detect_headings(self, pdf_path: str) -> List[HeadingSuggestion]:
        """Detect and classify headings in the document."""
        pdf_text = self._get_pdf_text(pdf_path)
        
        if not pdf_text or len(pdf_text.strip()) < 10:
            print("Warning: No extractable text for heading detection")
            return []
        
        prompt = f"""Analyze this PDF text and identify all headings. Classify each heading as level 1-6 (H1-H6) based on hierarchy and formatting.

Text content:
{pdf_text[:3000]}

Return JSON with structure:
{{
    "headings": [{{"text": "...", "level": 1-6}}]
}}"""
        
        try:
            # Use gpt-4o which supports JSON mode
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that returns JSON responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            suggestions = []
            
            for i, heading in enumerate(result.get("headings", [])):
                heading_text = heading.get("text", "").strip()
                if heading_text:  # Only add non-empty headings
                    suggestions.append(HeadingSuggestion(
                        element_id=f"heading_{i}",
                        text=heading_text,
                        level=heading.get("level", 1),
                        description=f"Detected as H{heading.get('level', 1)}",
                        confidence=0.85
                    ))
            
            return suggestions
            
        except Exception as e:
            print(f"Error in heading detection: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def detect_table_boundaries(self, pdf_path: str) -> List[TableSuggestion]:
        """Detect table boundaries and structure."""
        image_paths = self._pdf_to_images(pdf_path)
        if not image_paths:
            return []
        
        suggestions = []
        for i, image_path in enumerate(image_paths[:3]):  # Analyze first 3 pages
            base64_image = self._encode_image(image_path)
            
            prompt = """Analyze this PDF page and detect any tables. For each table, identify:
- Boundaries (x, y, width, height coordinates)
- Number of rows and columns
- Whether it has a header row

Return JSON:
{
    "tables": [{"boundaries": {"x": 0, "y": 0, "width": 200, "height": 100}, "rows": 3, "columns": 2, "has_header": true}]
}"""
            
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{base64_image}",
                                        "detail": "low"
                                    }
                                }
                            ]
                        }
                    ],
                    max_tokens=1000,
                    response_format={"type": "json_object"}
                )
                
                result = json.loads(response.choices[0].message.content)
                for table in result.get("tables", []):
                    suggestions.append(TableSuggestion(
                        element_id=f"table_{len(suggestions)}",
                        boundaries=table.get("boundaries", {}),
                        rows=table.get("rows", 0),
                        columns=table.get("columns", 0),
                        has_header=table.get("has_header", False),
                        description=f"Table detected on page {i+1}",
                        confidence=0.8
                    ))
            except Exception as e:
                print(f"Error detecting tables on page {i+1}: {e}")
        
        return suggestions
    
    def suggest_alt_text(self, pdf_path: str, image_descriptions: Optional[Dict[str, str]] = None) -> List[AltTextSuggestion]:
        """Generate alt-text suggestions for images."""
        image_paths = self._pdf_to_images(pdf_path)
        if not image_paths:
            return []
        
        suggestions = []
        for i, image_path in enumerate(image_paths[:5]):  # Analyze first 5 pages for images
            base64_image = self._encode_image(image_path)
            
            prompt = """Describe what you see in this image. Provide a concise, descriptive alt-text (50-125 characters) that would help a blind person understand the image's content and purpose.

Return JSON:
{
    "alt_text": "Description of the image"
}"""
            
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{base64_image}",
                                        "detail": "high"
                                    }
                                }
                            ]
                        }
                    ],
                    max_tokens=200,
                    response_format={"type": "json_object"}
                )
                
                result = json.loads(response.choices[0].message.content)
                alt_text = result.get("alt_text", "")
                
                if alt_text:
                    suggestions.append(AltTextSuggestion(
                        element_id=f"image_{i}",
                        image_id=f"img_{i}",
                        suggested_alt_text=alt_text,
                        description=f"Alt-text suggestion for image {i+1}",
                        confidence=0.9
                    ))
            except Exception as e:
                print(f"Error generating alt-text for image {i+1}: {e}")
        
        return suggestions
    
    def suggest_reading_order(self, pdf_path: str) -> ReadingOrderSuggestion:
        """Suggest optimal reading order for document elements."""
        pdf_text = self._get_pdf_text(pdf_path)
        
        prompt = f"""Analyze this PDF document and suggest the optimal reading order for accessibility. Identify all content elements and propose a logical sequence.

Text content:
{pdf_text[:3000]}

Return JSON with suggested reading order:
{{
    "current_order": ["element1", "element2", ...],
    "suggested_order": ["element1", "element2", ...],
    "reasoning": "Explanation of changes"
}}"""
        
        try:
            # Use gpt-4o which supports JSON mode
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that returns JSON responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            return ReadingOrderSuggestion(
                element_id="reading_order",
                current_order=result.get("current_order", []),
                suggested_order=result.get("suggested_order", []),
                description=result.get("reasoning", "Reading order optimization"),
                confidence=0.75
            )
            
        except Exception as e:
            print(f"Error suggesting reading order: {e}")
            return ReadingOrderSuggestion(
                element_id="reading_order",
                current_order=[],
                suggested_order=[],
                description="Could not analyze reading order",
                confidence=0.0
            )
    
    def explain_accessibility_issue(self, issue_description: str, pdf_path: str) -> AccessibilityIssue:
        """Explain why something is inaccessible."""
        pdf_text = self._get_pdf_text(pdf_path)[:2000]
        
        prompt = f"""An accessibility issue was found in a PDF document. Explain why this issue makes the document inaccessible and suggest remediation.

Issue: {issue_description}

PDF excerpt:
{pdf_text}

Provide a detailed explanation in JSON format:
{{
    "explanation": "Detailed explanation of why this is an accessibility issue",
    "remediation": "Step-by-step remediation guidance",
    "severity": "error|warning|info"
}}"""
        
        try:
            # Use gpt-4o which supports JSON mode
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that returns JSON responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            severity_str = result.get("severity", "warning").lower()
            severity = IssueSeverity.ERROR if severity_str == "error" else (
                IssueSeverity.WARNING if severity_str == "warning" else IssueSeverity.INFO
            )
            
            return AccessibilityIssue(
                issue_type="accessibility_violation",
                severity=severity,
                description=issue_description,
                explanation=result.get("explanation", ""),
                remediation=result.get("remediation", "")
            )
            
        except Exception as e:
            print(f"Error explaining accessibility issue: {e}")
            return AccessibilityIssue(
                issue_type="accessibility_violation",
                severity=IssueSeverity.WARNING,
                description=issue_description,
                explanation="Could not generate explanation",
                remediation="Review accessibility guidelines"
            )


def analyze_accessibility(pdf_path: str, api_key: str) -> List[AccessibilitySuggestion]:
    """
    Perform comprehensive accessibility analysis on a PDF.
    
    Args:
        pdf_path: Path to PDF file
        api_key: OpenAI API key
    
    Returns:
        List of accessibility suggestions
    """
    print(f"Starting accessibility analysis for: {pdf_path}")
    analyzer = AIAnalyzer(api_key)
    
    suggestions = []
    
    # Document structure inference
    print("Analyzing document structure...")
    try:
        structure_suggestions = analyzer.analyze_document_structure(pdf_path)
        print(f"  Structure analysis: {len(structure_suggestions)} suggestions")
        suggestions.extend(structure_suggestions)
    except Exception as e:
        print(f"  Structure analysis failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Heading detection
    print("Detecting headings...")
    try:
        heading_suggestions = analyzer.detect_headings(pdf_path)
        print(f"  Heading detection: {len(heading_suggestions)} suggestions")
        suggestions.extend(heading_suggestions)
    except Exception as e:
        print(f"  Heading detection failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Table boundary detection
    print("Detecting tables...")
    try:
        table_suggestions = analyzer.detect_table_boundaries(pdf_path)
        print(f"  Table detection: {len(table_suggestions)} suggestions")
        suggestions.extend(table_suggestions)
    except Exception as e:
        print(f"  Table detection failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Alt-text suggestions
    print("Suggesting alt-text...")
    try:
        alt_text_suggestions = analyzer.suggest_alt_text(pdf_path)
        print(f"  Alt-text suggestions: {len(alt_text_suggestions)} suggestions")
        suggestions.extend(alt_text_suggestions)
    except Exception as e:
        print(f"  Alt-text suggestion failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Reading order suggestion
    print("Suggesting reading order...")
    try:
        reading_order = analyzer.suggest_reading_order(pdf_path)
        if reading_order.suggested_order:
            print(f"  Reading order: 1 suggestion")
            suggestions.append(reading_order)
        else:
            print(f"  Reading order: no changes needed")
    except Exception as e:
        print(f"  Reading order suggestion failed: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"Total suggestions found: {len(suggestions)}")
    return suggestions

