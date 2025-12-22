#!/bin/bash
# Startup script for Docs2PDF web interface
# This script checks prerequisites and starts the Flask app

set -e

echo "=========================================="
echo "Starting Docs2PDF Web Interface"
echo "=========================================="
echo ""

# Check for OpenAI API key
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠ Warning: OPENAI_API_KEY is not set!"
    echo ""
    echo "To set your OpenAI API key:"
    echo "  1. Go to Repository Settings → Secrets → Codespaces"
    echo "  2. Add a secret named 'OPENAI_API_KEY' with your API key"
    echo "  3. Restart this Codespace or export it manually:"
    echo "     export OPENAI_API_KEY='your-key-here'"
    echo ""
    echo "⚠ Continuing without API key - AI features will not work!"
    echo "   You can still test the web interface, but document analysis will fail."
    echo ""
    # Don't exit - allow user to test the interface even without API key
fi

# Set default port if not set
export PORT=${PORT:-5000}
export FLASK_DEBUG=${FLASK_DEBUG:-True}

echo "Configuration:"
echo "  Port: $PORT"
echo "  Debug mode: $FLASK_DEBUG"
echo "  OpenAI API Key: ${OPENAI_API_KEY:0:10}..." # Show first 10 chars only
echo ""

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "Error: app.py not found. Are you in the project root?"
    exit 1
fi

echo "Starting Flask web server..."
echo "The web interface will be available at: http://localhost:$PORT"
echo "GitHub Codespaces will automatically forward this port."
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the Flask app
python run_web.py

