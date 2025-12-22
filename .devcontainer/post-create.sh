#!/bin/bash
# Post-create script for GitHub Codespaces
# This runs after the container is created to verify setup

set -e

echo "=========================================="
echo "Docs2PDF Codespace Setup Verification"
echo "=========================================="
echo ""

# Check Python version
echo "✓ Checking Python..."
python --version
echo ""

# Check Tesseract installation
echo "✓ Checking Tesseract OCR..."
if command -v tesseract &> /dev/null; then
    tesseract --version | head -n 1
else
    echo "  ⚠ Warning: Tesseract not found"
fi
echo ""

# Check Poppler (for PDF to image conversion)
echo "✓ Checking Poppler..."
if command -v pdftoppm &> /dev/null || command -v pdftocairo &> /dev/null; then
    echo "  ✓ Poppler utilities found"
else
    echo "  ⚠ Warning: Poppler not found (needed for PDF-to-image conversion)"
fi
echo ""

# Check Java installation
echo "✓ Checking Java..."
if command -v java &> /dev/null; then
    java -version 2>&1 | head -n 1
    echo "  JAVA_HOME: $JAVA_HOME"
else
    echo "  ⚠ Warning: Java not found"
fi
echo ""

# Check PDFix validator JAR
echo "✓ Checking PDFix validator..."
if ls validate-pdf-*.jar 1> /dev/null 2>&1; then
    JAR_FILE=$(ls validate-pdf-*.jar | head -n 1)
    echo "  Found: $JAR_FILE"
else
    echo "  ⚠ Warning: PDFix validator JAR not found"
    echo "  You may need to download it or set PDFIX_VALIDATOR_JAR_PATH"
fi
echo ""

# Check Python dependencies
echo "✓ Checking Python dependencies..."
python -c "import flask; print(f'  Flask: {flask.__version__}')" 2>/dev/null || echo "  ⚠ Flask not installed"
python -c "import openai; print(f'  OpenAI: {openai.__version__}')" 2>/dev/null || echo "  ⚠ OpenAI not installed"
python -c "import pypdf; print(f'  pypdf: {pypdf.__version__}')" 2>/dev/null || echo "  ⚠ pypdf not installed"
echo ""

# Create necessary directories
echo "✓ Creating directories..."
mkdir -p input output
echo "  Created: input/, output/"
echo ""

# Check for OpenAI API key
echo "✓ Checking environment variables..."
if [ -z "$OPENAI_API_KEY" ]; then
    echo "  ⚠ OPENAI_API_KEY not set"
    echo ""
    echo "  To set your OpenAI API key:"
    echo "  1. Go to Repository Settings → Secrets → Codespaces"
    echo "  2. Add a secret named 'OPENAI_API_KEY' with your API key"
    echo "  3. Restart this Codespace"
    echo ""
else
    echo "  ✓ OPENAI_API_KEY is set"
fi
echo ""

# Final instructions
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To start the web interface, run:"
echo "  python web/run_web.py"
echo ""
echo "Or use the startup script:"
echo "  bash web/start_web.sh"
echo ""
echo "The web interface will be available on port 5000."
echo "GitHub Codespaces will automatically forward this port."
echo ""

