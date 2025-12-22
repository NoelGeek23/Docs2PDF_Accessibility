# Next Steps - Getting Started with Docs2PDF

## 1. Install Dependencies

### Install Python Package
```bash
pip install -e .
```

This will install all required dependencies from `pyproject.toml`:
- pypdf
- python-docx
- python-pptx
- Pillow
- pdf2image
- openai
- pytesseract
- reportlab

### Install System Dependencies

#### Tesseract OCR (Required for OCR functionality)
- **Windows**: Download from https://github.com/UB-Mannheim/tesseract/wiki
- **macOS**: `brew install tesseract`
- **Linux**: `sudo apt-get install tesseract-ocr`

Verify installation:

**Windows CMD:**
```cmd
tesseract --version
```



**If you get "not recognized" error, use the helper script:**
```cmd
python setup_tesseract.py
```
This will automatically find Tesseract and configure it for you.

**Or manually configure using one of these methods:**

**Option 1: Set environment variable (recommended)**
```cmd
setx TESSERACT_CMD "C:\Program Files\Tesseract-OCR\tesseract.exe"
```
(Then restart your terminal/Python)

**Option 2: Configure in code**
Add this at the start of your scripts:
```python
from docs2pdf.config import set_tesseract_path
set_tesseract_path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
```

#### Java Runtime (Required for PAC testing)
- Download and install Java JDK or JRE
- Verify installation:
```bash
java -version
```

#### PDFix PDF Accessibility Validator
- Repository: https://github.com/pdfix/action-validate-pdf-pdfix-java
- A Java CLI tool for validating PDF accessibility (WCAG, PDF/UA)

**Setup PDFix Validator:**

**Option 1: Build from source (recommended)**
1. Clone the repository:
   ```cmd
   git clone https://github.com/pdfix/action-validate-pdf-pdfix-java
   cd action-validate-pdf-pdfix-java
   ```
2. Follow build instructions in the repository (requires Maven and PDFix SDK)
3. The compiled jar will be in the `target` directory
4. Copy the jar file to your project root

**✅ COMPLETED:** 

A pre-built jar file (`validate-pdf-0.6.3.jar`) has been downloaded from the GitHub releases and placed in your project root directory. 

The library will automatically detect and use this jar file when you run PDF accessibility validation. You can now use the library without needing to build from source!

To verify it's working:
```python
from docs2pdf import convert_to_accessible_pdf

result = convert_to_accessible_pdf(
    input_path="your_document.pdf",
    openai_api_key="your-key",
    run_pac=True  # This will use the PDFix validator
)
```

**Option 2: Use helper script**
```cmd
python setup_pdfix_validator.py
```
This will help you locate and configure the validator jar file.

**Configure the validator:**
- Place the jar file (e.g., `validate-pdf-*.jar`) in your project root
- The library will automatically find it
- Or specify the path when calling functions:
  ```python
  convert_to_accessible_pdf(..., pac_jar_path=r"C:\path\to\validate-pdf-0.6.3.jar")
  ```
  (Note: parameter name is `pac_jar_path` for backwards compatibility, but it uses PDFix validator)

## 2. Set Up OpenAI API Key

### Option 1: Environment Variable (Recommended)
```bash
# Windows (PowerShell)
$env:OPENAI_API_KEY="your-api-key-here"

# Windows (CMD)
set OPENAI_API_KEY=your-api-key-here

# Linux/macOS
export OPENAI_API_KEY="your-api-key-here"
```

### Option 2: Pass Directly in Code
Pass the API key as a parameter to functions (see examples below).

## 3. Test with a Single Document

### Basic Test
```python
from docs2pdf import convert_to_accessible_pdf

result = convert_to_accessible_pdf(
    input_path="test_document.docx",
    openai_api_key="your-api-key-here",
    interactive=True,  # Review suggestions
    run_pac=True,      # Run validation
)

print(f"✓ Output: {result['output_path']}")
print(f"✓ Validation passed: {result['summary']['validation_passed']}")
```

### Check Validation Results
```python
if not result['summary']['validation_passed']:
    print("\nValidation Errors:")
    for error in result['validation']['errors']:
        print(f"  - {error.description}")
```

## 4. Test Batch Processing

### Small Batch Test (5-10 documents)
```python
from docs2pdf import process_batch
from pathlib import Path

# Get test files
input_dir = Path("test_documents")
pdf_files = list(input_dir.glob("*.pdf"))[:10]  # Test with 10 files

results = process_batch(
    input_files=[str(f) for f in pdf_files],
    openai_api_key="your-api-key-here",
    output_dir="output_test",
    interactive=False,  # Auto-mode for batch
    run_pac=True,
)

print(f"\nBatch Results:")
print(f"  Processed: {results['processed']}/{results['total']}")
print(f"  Passed: {results['passed']}")
print(f"  Failed: {results['failed']}")
print(f"  Success rate: {results['success_rate']:.1%}")
```

## 5. Verify All Client Requirements

### Create a Test Script
```python
# test_requirements.py
from docs2pdf import convert_to_accessible_pdf, validate_pdf_requirements
from pathlib import Path

test_file = "test_form.pdf"  # Use a form for testing
is_form = "form" in test_file.lower()

result = convert_to_accessible_pdf(
    input_path=test_file,
    openai_api_key="your-api-key",
    interactive=False,
    run_pac=True,
)

# Check validation
validation = result.get('validation', {})
print("\n" + "="*60)
print("REQUIREMENTS CHECKLIST")
print("="*60)
print(f"✓ Proper tags: {validation.get('details', {}).get('has_tags', False)}")
print(f"✓ Searchable: {validation.get('details', {}).get('is_searchable', False)}")
print(f"✓ Alt text: {validation.get('details', {}).get('has_alt_text', False)}")
print(f"✓ Reading order: {validation.get('details', {}).get('has_logical_order', False)}")
print(f"✓ Form fields: {validation.get('details', {}).get('has_form_fields', False) if is_form else 'N/A'}")
print(f"✓ Document title: {validation.get('details', {}).get('has_title', False)}")
print(f"✓ Bookmarks: {validation.get('details', {}).get('has_bookmarks', False)}")
print(f"\nOVERALL: {'PASS' if validation.get('passed') else 'FAIL'}")
print("="*60)
```

## 6. Prepare for Production Use

### For 1,600 Documents

1. **Organize Input Files**
   - Collect all PDFs, Word docs, PowerPoint files, images
   - Organize by type if needed
   - Ensure file paths are accessible

2. **Set Up Output Directory**
   ```python
   output_dir = Path("accessible_output")
   output_dir.mkdir(exist_ok=True)
   ```

3. **Batch Processing Script**
   ```python
   # process_all_documents.py
   from docs2pdf import process_batch, BatchProcessor
   from pathlib import Path
   import os
   
   # Configuration
   INPUT_DIR = Path("input_documents")
   OUTPUT_DIR = Path("accessible_output")
   OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
   PAC_JAR_PATH = "pac.jar"  # Update with actual path
   
   # Get all files
   all_files = (
       list(INPUT_DIR.glob("*.pdf")) +
       list(INPUT_DIR.glob("*.docx")) +
       list(INPUT_DIR.glob("*.pptx")) +
       list(INPUT_DIR.glob("*.jpg")) +
       list(INPUT_DIR.glob("*.png"))
   )
   
   print(f"Found {len(all_files)} documents to process")
   
   # Process in batches (recommended: 50-100 at a time to avoid API limits)
   batch_size = 100
   all_results = []
   
   for i in range(0, len(all_files), batch_size):
       batch = all_files[i:i+batch_size]
       print(f"\nProcessing batch {i//batch_size + 1} ({len(batch)} files)...")
       
       results = process_batch(
           input_files=[str(f) for f in batch],
           openai_api_key=OPENAI_API_KEY,
           output_dir=str(OUTPUT_DIR),
           interactive=False,
           run_pac=True,
           pac_jar_path=PAC_JAR_PATH,
       )
       
       all_results.append(results)
       
       # Save progress after each batch
       processor = BatchProcessor(openai_api_key=OPENAI_API_KEY)
       processor.save_results(
           results,
           f"results_batch_{i//batch_size + 1}.json"
       )
   
   print("\n" + "="*60)
   print("BATCH PROCESSING COMPLETE")
   print("="*60)
   total_processed = sum(r['processed'] for r in all_results)
   total_passed = sum(r['passed'] for r in all_results)
   total_failed = sum(r['failed'] for r in all_results)
   
   print(f"Total processed: {total_processed}")
   print(f"Total passed: {total_passed}")
   print(f"Total failed: {total_failed}")
   print(f"Overall success rate: {total_passed/total_processed:.1%}" if total_processed > 0 else "N/A")
   ```

## 7. Monitor and Troubleshoot

### Common Issues

1. **OpenAI API Rate Limits**
   - Add delays between requests if processing large batches
   - Consider upgrading API tier for higher rate limits
   - Process in smaller batches

2. **OCR Performance**
   - OCR is slow for large documents
   - Consider processing OCR separately if needed
   - Adjust DPI settings in `pdf_ocr.py` if quality/speed tradeoff needed

3. **PAC Testing**
   - PAC can be slow for large documents
   - Consider running PAC separately if needed
   - Ensure Java is properly configured

4. **Memory Usage**
   - Large PDFs can use significant memory
   - Process in smaller batches if memory is constrained

### Logging and Monitoring

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('docs2pdf.log'),
        logging.StreamHandler()
    ]
)

# Use in your code
logging.info(f"Processing {file_path}")
```

## 8. Quality Assurance Checklist

Before processing all 1,600 documents:

- [ ] Test with 5-10 sample documents of each type (form, flyer, presentation, manual, memo)
- [ ] Verify OCR works correctly for scanned PDFs
- [ ] Verify form fields are preserved
- [ ] Verify bookmarks are created for large documents (>5 pages)
- [ ] Verify validation catches all requirement failures
- [ ] Verify PAC tests run successfully
- [ ] Check output PDFs manually with screen reader (NVDA, JAWS, or VoiceOver)
- [ ] Verify alt-text quality for images
- [ ] Test batch processing with 50-100 documents
- [ ] Monitor API usage and costs
- [ ] Set up error handling and logging

## 9. Optimization Tips

### For Large Batches

1. **Parallel Processing** (if API limits allow)
   ```python
   from concurrent.futures import ThreadPoolExecutor
   # Modify batch_processor.py to support true parallel processing
   ```

2. **Caching**
   - Cache AI suggestions if processing same documents multiple times
   - Cache OCR results for scanned PDFs

3. **Incremental Processing**
   - Process new/changed documents only
   - Skip already-processed documents

## 10. Final Validation

After processing all documents:

1. **Review Failed Documents**
   - Check error logs
   - Re-process with manual fixes if needed
   - Document common failure patterns

2. **Generate Final Report**
   ```python
   from docs2pdf.batch_processor import BatchProcessor
   
   processor = BatchProcessor()
   # Load all batch results
   # Generate comprehensive report
   report = processor.generate_report(combined_results)
   with open("final_report.txt", "w") as f:
       f.write(report)
   ```

3. **Quality Spot Checks**
   - Randomly select 50-100 documents for manual review
   - Test with actual screen readers
   - Verify accessibility compliance

## Questions or Issues?

- Check the main README.md for detailed API documentation
- Review error logs for specific issues
- Test individual components separately if needed
- Consider processing documents in smaller batches for easier debugging

