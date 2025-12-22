# Docs2PDF - Accessible PDF Converter with AI

Convert documents (Word, PowerPoint, images, forms, memos, manuals, etc.) to accessible PDFs with AI-powered structure inference, heading detection, table recognition, alt-text generation, and automated accessibility testing. Designed to meet strict accessibility requirements (PASS/FAIL validation) for compliance with PDF/UA and WCAG 2.1 standards.

## 🚀 Quick Start: Run in GitHub Codespaces

**The easiest way to get started - no installation required!**

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://github.com/codespaces/new)

1. Click the **"Code"** button above → **"Codespaces"** → **"Create codespace"**
2. Wait for the Codespace to build (~2-3 minutes)
3. Set your OpenAI API key: **Settings** → **Secrets** → **Codespaces** → Add `OPENAI_API_KEY`
4. Run: `python web/run_web.py` or `bash web/start_web.sh`
5. Click the port forwarding notification to open the web interface
6. Upload your PDF and make it accessible!

📖 **[Full Codespaces Guide →](docs/CODESPACES.md)**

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
- **Strict Validation**: PASS/FAIL validation to ensure all accessibility requirements are met
- **Interactive Review**: Review and modify AI suggestions before applying
- **Automated Testing**: Run PDFix PDF Accessibility Validator tests automatically

## Installation

### Option 1: GitHub Codespaces (Recommended - No Installation)

See the [Quick Start](#-quick-start-run-in-github-codespaces) section above or the [full Codespaces guide](docs/CODESPACES.md).

### Option 2: Local Installation

See the [full installation guide](docs/README_FULL.md#installation) for detailed instructions.

**Quick install:**
```bash
pip install -e .
```

**Prerequisites:**
- Python 3.12+
- Java Runtime (for PDFix validator)
- Tesseract OCR (for image OCR)
- OpenAI API key

## Configuration

### Environment Variables

Create a `.env` file (copy from `.env.example`):

```bash
OPENAI_API_KEY=sk-your-api-key-here
```

Or set as environment variable:
```bash
export OPENAI_API_KEY="sk-your-api-key-here"
```

See [`.env.example`](.env.example) for all available options.

## Usage

### Web Interface (Recommended)

**In Codespaces:**
```bash
python web/run_web.py
# Then click the port forwarding notification
```

**Local:**
```bash
python web/run_web.py
# Open http://localhost:5000
```

### Command Line

```python
from docs2pdf import convert_to_accessible_pdf

result = convert_to_accessible_pdf(
    "document.pdf",
    "accessible.pdf",
    openai_api_key="sk-your-key"
)

print(f"Created: {result['output_path']}")
print(f"Applied {len(result['accepted_suggestions'])} suggestions")
```

See the [full documentation](docs/README_FULL.md) for more examples.

## Documentation

- **[Full README](docs/README_FULL.md)** - Complete documentation
- **[Codespaces Guide](docs/CODESPACES.md)** - Running in GitHub Codespaces
- **[Docker Guide](docs/README_DOCKER.md)** - Docker setup
- **[Environment Setup](docs/ENV_SETUP.md)** - Environment configuration

## Project Structure

```
docs2pdf/
├── docs/              # Documentation
├── web/               # Web application (Flask)
│   ├── app.py        # Main Flask app
│   ├── run_web.py    # Web server startup script
│   └── templates/    # HTML templates
├── scripts/           # Setup and utility scripts
├── examples/          # Example usage scripts
├── tests/             # Test files
└── docs2pdf/          # Core library package
```

## Supported Formats

**Input:** PDF, DOCX, PPTX, JPG, PNG, TIFF  
**Output:** Accessible PDF (PDF/UA compliant)

## Requirements

- Python 3.12+
- OpenAI API key (for AI features)
- Java (for PDFix validator)
- Tesseract OCR (for image OCR)

All dependencies are included when running in GitHub Codespaces or Docker.

## License

[Add your license here]

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

## Support

- 📖 [Documentation](docs/README_FULL.md)
- 🐛 [Report Issues](https://github.com/yourusername/docs2pdf/issues)
- 💬 [Discussions](https://github.com/yourusername/docs2pdf/discussions)
