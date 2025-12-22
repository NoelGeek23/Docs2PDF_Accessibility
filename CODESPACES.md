# Running Docs2PDF in GitHub Codespaces

GitHub Codespaces provides a pre-configured development environment where you can run Docs2PDF directly in your browser. No local installation required!

## Quick Start

1. **Open the repository** on GitHub
2. Click the **"Code"** button (green button)
3. Select the **"Codespaces"** tab
4. Click **"Create codespace on main"** (or your preferred branch)
5. Wait for the Codespace to build (takes 2-3 minutes)
6. Once ready, set your OpenAI API key (see below)
7. Run the web interface: `python run_web.py` or `bash start_web.sh`
8. Click the port forwarding notification to open the web interface

That's it! You can now upload PDFs and make them accessible.

## Setting Up Your OpenAI API Key

### Option 1: Using GitHub Secrets (Recommended)

1. Go to your repository on GitHub
2. Navigate to **Settings** → **Secrets and variables** → **Codespaces**
3. Click **"New repository secret"**
4. Name: `OPENAI_API_KEY`
5. Value: Your OpenAI API key (starts with `sk-`)
6. Click **"Add secret"**
7. Restart your Codespace (or create a new one)

The API key will be automatically available in your Codespace environment.

### Option 2: Manual Setup in Codespace

If you prefer to set it manually:

```bash
export OPENAI_API_KEY='sk-your-api-key-here'
```

To make it persistent for the current Codespace session, add it to your shell profile:

```bash
echo 'export OPENAI_API_KEY="sk-your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

## Starting the Web Interface

Once your Codespace is ready and your API key is set:

### Method 1: Using the Startup Script (Recommended)

```bash
bash start_web.sh
```

This script will:
- Check for required environment variables
- Verify dependencies
- Start the Flask web server on port 5000

### Method 2: Using Python Directly

```bash
python run_web.py
```

### Method 3: Using Flask Directly

```bash
python app.py
```

## Accessing the Web Interface

1. After starting the web server, GitHub Codespaces will automatically detect port 5000
2. A notification will appear: **"Port 5000 is available"**
3. Click **"Open in Browser"** or click the port in the **Ports** tab
4. The web interface will open in a new tab

You can also manually forward the port:
- Go to the **Ports** tab in VS Code
- Find port 5000
- Click the globe icon to open in browser

## Using the Web Interface

1. **Upload a document**: Drag and drop or click to select
   - Supported formats: PDF, DOCX, PPTX, images (JPG, PNG, TIFF)
   - Maximum file size: 100 MB

2. **Wait for analysis**: The system will:
   - Convert your document to PDF (if needed)
   - Analyze it with AI for accessibility improvements
   - Generate suggestions for headings, tables, alt-text, etc.

3. **Review suggestions**: 
   - See visual markers on the PDF preview
   - Review each suggestion with accept/reject buttons
   - See confidence scores for each suggestion

4. **Apply changes**: 
   - Select which suggestions to apply
   - Click "Apply Selected Suggestions"
   - Wait for processing

5. **Download**: 
   - Download your accessible PDF
   - View validation results

## Troubleshooting

### "OPENAI_API_KEY not set" Warning

**Solution**: Set your API key using GitHub Secrets (see above) or export it manually.

### Port 5000 Not Forwarding

**Solution**: 
- Check that the Flask app is running: `python run_web.py`
- Manually forward the port: Go to **Ports** tab → Right-click port 5000 → **Port Visibility** → **Public**

### "Tesseract not found" Warning

**Solution**: Tesseract is pre-installed in the Docker image. If you see this warning, try:
```bash
which tesseract
tesseract --version
```

If it's not found, the post-create script will show instructions.

### "Java not found" Warning

**Solution**: Java is pre-installed in the Docker image. Verify with:
```bash
java -version
echo $JAVA_HOME
```

### "PDFix validator JAR not found" Warning

**Solution**: The JAR file should be included in the repository. If missing:
1. Check if `validate-pdf-*.jar` exists in the project root
2. If not, download it from the [PDFix repository](https://github.com/pdfix/action-validate-pdf-pdfix-java)
3. Place it in the project root

### Web Interface Not Loading

**Solution**:
1. Verify the Flask app is running: Check terminal output
2. Check port forwarding: Look for port 5000 in the **Ports** tab
3. Try accessing via the forwarded URL directly
4. Check for errors in the terminal

### "No suggestions found"

**Possible causes**:
- PDF-to-image conversion failed (missing poppler)
- OpenAI API error (check API key and quota)
- Document already well-structured

**Solution**: Check the debug information in the response. The system will show detailed diagnostics.

## Environment Variables

The following environment variables are available:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | None | Your OpenAI API key |
| `TESSERACT_CMD` | No | `/usr/bin/tesseract` | Path to Tesseract executable |
| `PDFIX_VALIDATOR_JAR_PATH` | No | Auto-detected | Path to PDFix validator JAR |
| `LOG_LEVEL` | No | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `PORT` | No | `5000` | Port for web interface |
| `FLASK_DEBUG` | No | `False` | Enable Flask debug mode |

## File Persistence

Files uploaded and processed in Codespaces are stored in the container. To persist files:

1. **Download processed PDFs**: Use the download button in the web interface
2. **Use Git**: Commit and push files you want to keep
3. **Export from Codespace**: Use the file explorer to download files

## Stopping the Web Server

Press `Ctrl+C` in the terminal where the Flask app is running.

## Additional Resources

- [GitHub Codespaces Documentation](https://docs.github.com/en/codespaces)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [PDFix PDF Accessibility Validator](https://github.com/pdfix/action-validate-pdf-pdfix-java)

## Getting Help

If you encounter issues:

1. Check the terminal output for error messages
2. Review the troubleshooting section above
3. Check the [main README](README.md) for general documentation
4. Open an issue on GitHub with:
   - Error messages
   - Steps to reproduce
   - Codespace environment details

