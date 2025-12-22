# AI Analysis Troubleshooting Guide

If you're seeing **0 suggestions found** when processing PDFs, here are the most common causes and solutions:

## Common Issues

### 1. Poppler Not Installed (Most Common)

**Symptom:** No suggestions found, especially for PDFs with images or complex layouts.

**Cause:** The AI analyzer uses `pdf2image` which requires `poppler` binaries to convert PDFs to images for vision-based analysis.

**Solution:**

**Windows:**
1. Download poppler from: https://github.com/oschwartz10612/poppler-windows/releases/
2. Extract to a folder (e.g., `C:\poppler`)
3. Add `C:\poppler\Library\bin` to your system PATH
4. Restart your terminal/IDE

**macOS:**
```bash
brew install poppler
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install poppler-utils
```

**Verify installation:**
```bash
pdftoppm -h  # Should show help text
```

### 2. OpenAI API Issues

**Symptom:** No suggestions, or errors in console about API calls.

**Possible causes:**
- Invalid API key
- API rate limits exceeded
- Network connectivity issues
- Insufficient API credits

**Solution:**
- Verify your API key in `.env` file
- Check OpenAI dashboard for usage/credits
- Ensure you have access to GPT-4 Vision models
- Check network connectivity

### 3. PDF Already Well-Structured

**Symptom:** 0 suggestions but validation still fails.

**Cause:** The PDF might already have structure, but it's missing accessibility tags. The AI analyzer might not detect issues that require structural changes.

**Note:** This is less likely if validation is failing. The validation checks for tags, alt-text, etc., which the AI should detect.

### 4. Empty or Corrupted PDF

**Symptom:** No suggestions found.

**Cause:** PDF has no extractable content.

**Solution:** Verify the PDF opens correctly in a PDF viewer and has readable content.

## Debugging Steps

1. **Check Console Output:**
   When running via web interface, check the server console for error messages like:
   - "Error in AI analysis: ..."
   - "Warning: Could not convert PDF to images: ..."
   - "Error in heading detection: ..."

2. **Test PDF-to-Image Conversion:**
   ```python
   from pdf2image import convert_from_path
   images = convert_from_path("your_file.pdf")
   print(f"Converted {len(images)} pages")
   ```

3. **Test OpenAI API:**
   ```python
   from openai import OpenAI
   client = OpenAI(api_key="your-key")
   # Test a simple call
   response = client.chat.completions.create(
       model="gpt-4",
       messages=[{"role": "user", "content": "Hello"}]
   )
   print(response.choices[0].message.content)
   ```

4. **Enable Debug Mode:**
   Set environment variable:
   ```bash
   DEBUG=true python run_web.py
   ```
   This will show full tracebacks for errors.

## Expected Behavior

- **PDFs with text and structure:** Should find heading, table, and structure suggestions
- **PDFs with images:** Should find alt-text suggestions
- **Scanned PDFs:** Will trigger OCR first, then AI analysis
- **Well-tagged PDFs:** May find fewer suggestions, but validation should pass

## Getting Help

If issues persist:
1. Check server console logs for detailed error messages
2. Verify all prerequisites are installed (poppler, Java, Tesseract)
3. Test with a simple PDF first (1-2 pages, text-based)
4. Check OpenAI API status and account credits

