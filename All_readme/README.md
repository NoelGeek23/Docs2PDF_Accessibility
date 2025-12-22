# Docs2PDF - Accessible PDF Converter with AI

Convert documents (Word, PowerPoint, images, forms, memos, manuals, etc.) to accessible PDFs with AI-powered structure inference, heading detection, table recognition, alt-text generation, and automated accessibility testing. Designed to meet strict accessibility requirements (PASS/FAIL validation) for compliance with PDF/UA and WCAG 2.1 standards.

## Features

- **Document Conversion**: Convert Word documents (.docx), PowerPoint presentations (.pptx), images (.jpg, .png, .tiff), and existing PDFs to accessible PDFs
- **OCR Support**: Automatically detect and OCR scanned PDFs to make them searchable
- **Form Field Preservation**: Preserve fillable form fields when processing form PDFs
- **Batch Processing**: Process hundreds or thousands of documents efficiently
- **AI-Powered Analysis**: Use OpenAI API to:
  - Infer document structure
  - Detect and classify headings (H1-H6)
  - Detect table boundaries and structure
  - Detect lists (ordered/unordered)
  - Generate alt-text suggestions for images, charts, and graphs
  - Suggest optimal reading order
  - Explain accessibility issues
- **PDF Accessibility Enhancements**: 
  - Add proper PDF tags (headings, lists, tables, paragraphs)
  - Set logical reading order
  - Add alt-text for images
  - Add document title metadata
  - Generate bookmarks for large documents (>5 pages)
- **Strict Validation**: PASS/FAIL validation to ensure all accessibility requirements are met:
  - Proper tags (headings, lists, tables) ✓
  - Searchable (no scanned images) ✓
  - Alt text for images, charts, graphs ✓
  - Logical reading order ✓
  - Screen reader compatible ✓
  - Fillable form fields (where applicable) ✓
  - Document title ✓
  - Bookmarks for large documents ✓
- **Interactive Review**: Review and modify AI suggestions before applying
- **Automated Testing**: Run PDFix PDF Accessibility Validator tests automatically

## Installation

### Prerequisites

1. **Python 3.12+**
2. **Java Runtime** (for PDFix validator):
   - Download and install Java JDK or JRE
   - Verify installation: `java -version`

3. **Tesseract OCR** (for image OCR):
   - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - macOS: `brew install tesseract`
   - Linux: `sudo apt-get install tesseract-ocr`

4. **PDFix PDF Accessibility Validator**:
   - Repository: [github.com/pdfix/action-validate-pdf-pdfix-java](https://github.com/pdfix/action-validate-pdf-pdfix-java)
   - Build from source or download pre-built jar
   - Place the jar file in project root or specify the path
   - Used for validating PDF accessibility compliance

### Install the Package

```bash
pip install -e .
```

Or install dependencies directly:

```bash
pip install pypdf python-docx python-pptx Pillow pdf2image openai pytesseract reportlab
```

## Configuration

### Environment Variables

**Option 1: Using .env file (Recommended)**

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```

3. The library will automatically load variables from `.env`

**Option 2: Environment Variables**

Set your OpenAI API key as an environment variable:

```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY="your-api-key-here"

# Windows (CMD)
set OPENAI_API_KEY=your-api-key-here

# Linux/macOS
export OPENAI_API_KEY="your-api-key-here"
```

**Option 3: Pass directly**

Or pass it directly to the function (see usage examples below).

**Available Environment Variables:**
- `OPENAI_API_KEY` (required) - OpenAI API key
- `TESSERACT_CMD` (optional) - Path to Tesseract executable
- `PDFIX_VALIDATOR_JAR_PATH` (optional) - Path to PDFix validator jar
- `LOG_LEVEL` (optional) - Logging level (DEBUG, INFO, WARNING, ERROR)

## Usage

### Basic Usage

```python
from docs2pdf import convert_to_accessible_pdf

# Convert a document to accessible PDF
result = convert_to_accessible_pdf(
    input_path="document.docx",
    output_path="document_accessible.pdf",
    openai_api_key="your-api-key-here",
    interactive=True,  # Review suggestions interactively
    run_pac=True,      # Run PDFix validation automatically
)

print(f"Output PDF: {result['output_path']}")
print(f"Suggestions found: {result['summary']['suggestions_found']}")
print(f"Suggestions accepted: {result['summary']['suggestions_accepted']}")
```

### Non-Interactive Mode

```python
result = convert_to_accessible_pdf(
    input_path="presentation.pptx",
    openai_api_key="your-api-key-here",
    interactive=False,  # Auto-accept high-confidence suggestions
    auto_accept_confidence_threshold=0.85,  # Accept suggestions with 85%+ confidence
)
```

### Step-by-Step API

For more control over the conversion process:

```python
from docs2pdf import convert_with_step_by_step_api

result = convert_with_step_by_step_api(
    input_path="image.png",
    openai_api_key="your-api-key-here",
)

# Access intermediate results
print(f"Document type: {result['document']['type']}")
print(f"PDF created: {result['pdf_path']}")
print(f"AI suggestions: {len(result['suggestions'])}")
print(f"PDFix validation passed: {result['pac_report'].passed}")
```

### With PDFix Validator Custom Path

```python
result = convert_to_accessible_pdf(
    input_path="document.docx",
    openai_api_key="your-api-key-here",
    pac_jar_path="C:/path/to/validate-pdf-0.6.3.jar",  # Specify PDFix validator jar path
)
```

### With Custom Metadata

```python
result = convert_to_accessible_pdf(
    input_path="document.docx",
    openai_api_key="your-api-key-here",
    metadata={
        "title": "Accessible Document",
        "author": "John Doe",
        "language": "en"
    },
)
```

### Individual Components

You can also use individual components separately:

```python
from docs2pdf.converter import convert_to_pdf
from docs2pdf.ai_analyzer import analyze_accessibility, AIAnalyzer
from docs2pdf.accessibility import enhance_pdf_accessibility
from docs2pdf.pdfix_validator import run_pdfix_validation
from docs2pdf.interactive import review_suggestions

# 1. Convert document to PDF
pdf_path = convert_to_pdf("document.docx", use_ocr=True)

# 2. Analyze with AI
suggestions = analyze_accessibility(pdf_path, "your-api-key")

# 3. Review suggestions
accepted = review_suggestions(suggestions, interactive=True)

# 4. Enhance PDF
enhanced_path = enhance_pdf_accessibility(
    pdf_path,
    suggestions=accepted,
    output_path="enhanced.pdf"
)

# 5. Test with PDFix validator
pac_report = run_pdfix_validation(enhanced_path)
if pac_report.passed:
    print("✓ PDF is accessible!")
else:
    print(f"✗ Found {len(pac_report.errors)} errors")
```

## Web Interface

Docs2PDF includes a web interface for easy document conversion through a browser.

### Starting the Web Server

```bash
# Option 1: Using the convenience script
python run_web.py

# Option 2: Using Flask directly
python app.py

# Option 3: Using environment variables
PORT=8080 FLASK_DEBUG=True python app.py
```

The web interface will be available at `http://localhost:5000` (or the port you specified).

### Using the Web Interface

1. Open your browser and navigate to `http://localhost:5000`
2. Upload a document (PDF, DOCX, PPTX, or image file)
3. Optionally add metadata (title, author, language)
4. Click "Convert to Accessible PDF"
5. Wait for processing to complete
6. Download the accessible PDF

The web interface automatically:
- Converts documents to PDF
- Runs AI analysis for accessibility improvements
- Applies high-confidence suggestions automatically
- Runs PDFix validation
- Checks accessibility requirements
- Provides OCR for scanned documents

### Web Interface Features

- **Drag & Drop Upload**: Simply drag files into the upload area
- **Real-time Progress**: See processing status as your document is converted
- **Detailed Results**: View validation results, suggestions applied, and accessibility scores
- **Direct Download**: Download your accessible PDF immediately after processing
- **Automatic Cleanup**: Temporary files are automatically cleaned up after 24 hours

## API Reference

### Main Functions

#### `convert_to_accessible_pdf(input_path, output_path=None, openai_api_key=None, interactive=True, run_pac=True, pac_jar_path=None, metadata=None, use_ocr=True, auto_accept_confidence_threshold=0.9)`

Convert a document to an accessible PDF.

**Parameters:**
- `input_path` (str): Path to input document
- `output_path` (str, optional): Output PDF path (defaults to input path with .pdf extension)
- `openai_api_key` (str, optional): OpenAI API key (can also use OPENAI_API_KEY env var)
- `interactive` (bool): Review suggestions interactively (default: True)
- `run_pac` (bool): Run PDFix validation after conversion (default: True)
- `pac_jar_path` (str, optional): Path to PDFix validator jar file (parameter name kept for compatibility)
- `metadata` (dict, optional): PDF metadata (title, author, language)
- `use_ocr` (bool): Use OCR for images (default: True)
- `auto_accept_confidence_threshold` (float): Confidence threshold for auto-acceptance (default: 0.9)

**Returns:** Dictionary with conversion results

#### `convert_with_step_by_step_api(input_path, openai_api_key=None, output_path=None)`

Step-by-step conversion API for more control.

### Data Models

- `AccessibilitySuggestion`: Base class for suggestions
- `HeadingSuggestion`: Heading detection/classification
- `TableSuggestion`: Table boundary and structure
- `AltTextSuggestion`: Alt-text for images
- `ReadingOrderSuggestion`: Reading order changes
- `AccessibilityIssue`: Issues found by PDFix validator/AI
- `PACReport`: PDFix validation results (model name kept for compatibility)

## Supported File Formats

### Input Formats
- Microsoft Word (.docx) - Forms, memos, manuals
- Microsoft PowerPoint (.pptx) - Presentations
- Images (.jpg, .jpeg, .png, .tiff, .tif) - Flyers, scanned documents (with OCR)
- PDF (.pdf) - Existing PDFs, scanned PDFs (will be OCR'd if needed), forms

### Output Format
- PDF (.pdf) with full accessibility features and PASS/FAIL validation

## How It Works

1. **Document Conversion**: Convert source documents to PDF format
2. **AI Analysis**: Use OpenAI API to analyze document structure and identify accessibility improvements
3. **Interactive Review**: Review AI suggestions (if interactive mode enabled)
4. **PDF Enhancement**: Apply accepted suggestions to add tags, structure, alt-text, etc.
5. **PDFix Validation**: Automatically test the PDF with PDFix PDF Accessibility Validator

## AI Features

### Document Structure Inference
The AI analyzes the document layout and content to infer logical structure, identifying paragraphs, sections, and content organization.

### Heading Detection
Automatically detects headings in the document and classifies them as H1-H6 based on hierarchy and formatting.

### Table Boundary Detection
Identifies tables in the document and detects their boundaries, rows, columns, and header information.

### Alt-Text Suggestions
Generates descriptive alternative text for images that helps screen reader users understand image content.

### Reading Order Suggestions
Proposes optimal reading order for document elements to ensure logical flow for assistive technologies.

### Accessibility Explanations
Explains why certain elements fail accessibility checks and provides remediation guidance.

## Troubleshooting

### Java Not Found
If you get an error about Java not being found:
- Install Java JDK or JRE
- Ensure `java` is in your PATH
- Verify with: `java -version`

### PDFix Validator Jar Not Found
- Build PDFix validator from [github.com/pdfix/action-validate-pdf-pdfix-java](https://github.com/pdfix/action-validate-pdf-pdfix-java)
- Run `python setup_pdfix_validator.py` to help locate the jar file
- Specify the path using `pac_jar_path` parameter
- Or place the jar file in project root (it will be auto-detected)

### OCR Not Working
- Install Tesseract OCR
- Ensure `tesseract` command is available in PATH
- On Windows, you may need to specify the Tesseract path in code

### OpenAI API Errors
- Verify your API key is correct
- Check your OpenAI account has sufficient credits
- Ensure you have access to GPT-4 models (required for some features)

## Client Requirements Compliance

This tool is designed to meet strict accessibility requirements for batch processing of ~1,600 documents:

✅ **Proper Tags**: Headings (H1-H6), lists, tables, paragraphs  
✅ **Searchable**: Automatic OCR for scanned PDFs  
✅ **Alt Text**: AI-generated alt-text for images, charts, graphs  
✅ **Logical Reading Order**: Structure tree ensures proper order  
✅ **Screen Reader Compatible**: Full PDF/UA tagging  
✅ **Fillable Form Fields**: Preserved when processing forms  
✅ **Document Title**: Required metadata  
✅ **Bookmarks**: Auto-generated for documents >5 pages  

**Validation**: Each document is validated against all requirements with PASS/FAIL results. Failed documents are automatically flagged with detailed error reports.

## Limitations

- PDF accessibility tagging is complex - this library provides a foundation but may not handle all edge cases
- PDFix validator output parsing handles duplicate MCID detection
- Some complex Office documents may require additional conversion tools
- AI suggestions require manual review for accuracy (can be automated with confidence thresholds)
- OCR quality depends on input image quality
- Form field preservation may require manual verification for complex forms

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

[Add your license here]

## References

- [PDFix PDF Accessibility Validator](https://github.com/pdfix/action-validate-pdf-pdfix-java)
- [PDF/UA Standard](https://www.pdfa.org/pdf-ua-iso-14289/)
- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [OpenAI API Documentation](https://platform.openai.com/docs)

