# Docs2PDF - Complete Documentation

This is the full documentation for Docs2PDF. For a quick start guide, see the [main README](../README.md).

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Web Interface](#web-interface)
- [Troubleshooting](#troubleshooting)

## Features

- **Document Conversion**: Convert Word documents (.docx), PowerPoint presentations (.pptx), images (.jpg, .png, .tiff), and existing PDFs to accessible PDFs
- **OCR Support**: Automatically detect and OCR scanned PDFs to make them searchable
- **Form Field Preservation**: Preserve fillable form fields when processing form PDFs
- **Batch Processing**: Process hundreds or thousands of documents efficiently
- **AI-Powered Analysis**: Use OpenAI API for accessibility improvements
- **PDF Accessibility Enhancements**: Add proper tags, structure, alt-text, metadata
- **Strict Validation**: PASS/FAIL validation for PDF/UA compliance
- **Interactive Review**: Review and modify AI suggestions before applying
- **Automated Testing**: Run PDFix PDF Accessibility Validator tests automatically

## Installation

See the [main README](../README.md) for installation instructions.

## Configuration

See [Environment Setup Guide](ENV_SETUP.md) for detailed configuration instructions.

## Usage

### Basic Usage

```python
from docs2pdf import convert_to_accessible_pdf

result = convert_to_accessible_pdf(
    input_path="document.docx",
    output_path="document_accessible.pdf",
    openai_api_key="your-api-key-here",
    interactive=True,
    run_pac=True,
)
```

### Web Interface

See the [main README](../README.md) or [Codespaces Guide](CODESPACES.md) for web interface instructions.

## API Reference

See the [main README](../README.md) for API reference details.

## Troubleshooting

### Common Issues

- **Java Not Found**: Install Java JDK or JRE and ensure it's in your PATH
- **PDFix Validator Jar Not Found**: Run `python scripts/setup_pdfix_validator.py` or specify the path
- **OCR Not Working**: Install Tesseract OCR and ensure it's in your PATH
- **OpenAI API Errors**: Verify your API key and check your account credits

For more detailed troubleshooting, see the [main README](../README.md).

## Additional Resources

- [PDFix PDF Accessibility Validator](https://github.com/pdfix/action-validate-pdf-pdfix-java)
- [PDF/UA Standard](https://www.pdfa.org/pdf-ua-iso-14289/)
- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [OpenAI API Documentation](https://platform.openai.com/docs)

